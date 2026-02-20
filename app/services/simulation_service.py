from __future__ import annotations

import asyncio
import random
from datetime import datetime, timedelta

from sqlalchemy import desc, insert, select, update
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.config import settings
from app.db.session import engine
from app.db.tables import (
    drone_telemetry,
    drones,
    order_items,
    orders,
    products,
    route_points,
    routes,
)
from app.realtime.manager import drone_hub, order_hub
from app.services.cold_chain_service import check_temperature
from app.services.dispatch_service import auto_dispatch_ready_orders
from app.services.inventory_service import confirm_out_for_order
from app.utils.geo import estimate_eta_minutes, haversine_m


def _random_env(cold_chain_type: str) -> tuple[float, int]:
    if cold_chain_type in {"frozen"}:
        temp = random.uniform(-8.0, -2.0)
    elif cold_chain_type in {"cold", "chilled"}:
        temp = random.uniform(2.0, 6.0)
    else:
        temp = random.uniform(6.0, 12.0)
    humidity = int(random.uniform(45.0, 75.0))
    return float(f"{temp:.2f}"), humidity


def _nearest_index(points: list[tuple[float, float]], current: tuple[float, float]) -> int:
    if not points:
        return 0
    min_idx = 0
    min_dist = float("inf")
    for idx, pt in enumerate(points):
        dist = haversine_m(current[0], current[1], pt[0], pt[1])
        if dist < min_dist:
            min_dist = dist
            min_idx = idx
    return min_idx


def _move_along_path(points: list[tuple[float, float]], step_m: float) -> tuple[tuple[float, float], bool]:
    if len(points) <= 1:
        return points[-1], True
    remaining = step_m
    current = points[0]
    for idx in range(1, len(points)):
        target = points[idx]
        seg_dist = haversine_m(current[0], current[1], target[0], target[1])
        if seg_dist <= 0:
            current = target
            continue
        if remaining < seg_dist:
            ratio = remaining / seg_dist
            lat = current[0] + (target[0] - current[0]) * ratio
            lng = current[1] + (target[1] - current[1]) * ratio
            return (lat, lng), False
        remaining -= seg_dist
        current = target
    return current, True


def _remaining_distance(points: list[tuple[float, float]]) -> float:
    if len(points) <= 1:
        return 0.0
    total = 0.0
    for idx in range(1, len(points)):
        total += haversine_m(points[idx - 1][0], points[idx - 1][1], points[idx][0], points[idx][1])
    return total


async def _complete_delivery(conn: AsyncConnection, order: dict, drone_id: int) -> None:
    now = datetime.utcnow()
    items_result = await conn.execute(
        select(order_items.c.product_id, order_items.c.quantity).where(order_items.c.order_id == order["id"])
    )
    items = [dict(r) for r in items_result.mappings().all()]
    if order.get("origin_delivery_point_id") and items:
        try:
            await confirm_out_for_order(
                conn,
                delivery_point_id=int(order["origin_delivery_point_id"]),
                order_id=int(order["id"]),
                items=items,
            )
        except Exception:
            pass

        for it in items:
            line_total = float(it["quantity"]) * float(
                (
                    await conn.execute(select(products.c.price).where(products.c.id == int(it["product_id"])))
                ).scalar()
                or 0
            )
            await conn.execute(
                update(products)
                .where(products.c.id == int(it["product_id"]))
                .values(
                    sales=products.c.sales + int(it["quantity"]),
                    sales_amount=products.c.sales_amount + line_total,
                )
            )

    await conn.execute(
        update(orders)
        .where(orders.c.id == order["id"])
        .values(
            status="delivered",
            proof_photo_url=f"https://mock-storage.lacc.com/proofs/order_{order['order_no']}_delivery.jpg",
            eta_at=now,
            updated_at=now
        )
    )
    await conn.execute(
        update(drones)
        .where(drones.c.id == drone_id)
        .values(status="idle", last_seen_at=now)
    )
    await conn.execute(
        update(routes)
        .where(routes.c.order_id == order["id"])
        .values(status="completed", updated_at=now)
    )

    await order_hub.broadcast(
        str(order["id"]),
        {
            "type": "status_update",
            "order_id": order["id"],
            "status": "delivered",
            "proof_photo_url": f"https://mock-storage.lacc.com/proofs/order_{order['order_no']}_delivery.jpg"
        },
    )
    await order_hub.broadcast(
        "orders",
        {"type": "order_event", "summary": f"Order {order['order_no']} status: delivered"},
    )


async def simulate_flights_once(conn: AsyncConnection) -> int:
    result = await conn.execute(
        select(
            orders.c.id,
            orders.c.order_no,
            orders.c.status,
            orders.c.drone_id,
            orders.c.origin_delivery_point_id,
            orders.c.cold_chain_type,
            orders.c.ship_lat,
            orders.c.ship_lng,
        )
        .where(orders.c.status.in_(["dispatched", "in_transit"]), orders.c.drone_id.is_not(None))
        .order_by(orders.c.updated_at.asc())
    )
    active_orders = [dict(r) for r in result.mappings().all()]
    if not active_orders:
        return 0

    moved = 0
    step_seconds = max(1, int(settings.flight_simulation_interval_sec))
    for order in active_orders:
        drone_id = int(order["drone_id"])
        route_result = await conn.execute(select(routes).where(routes.c.order_id == order["id"]).limit(1))
        route = route_result.mappings().first()
        if not route:
            continue
        pts_result = await conn.execute(
            select(route_points.c.seq, route_points.c.lat, route_points.c.lng)
            .where(route_points.c.route_id == route["id"])
            .order_by(route_points.c.seq)
        )
        pts_rows = pts_result.mappings().all()
        if not pts_rows:
            continue
        route_pts = [(float(p["lat"]), float(p["lng"])) for p in pts_rows]

        telemetry_result = await conn.execute(
            select(drone_telemetry)
            .where(drone_telemetry.c.order_id == order["id"])
            .order_by(desc(drone_telemetry.c.recorded_at))
            .limit(1)
        )
        last_telemetry = telemetry_result.mappings().first()

        if last_telemetry:
            current = (float(last_telemetry["lat"]), float(last_telemetry["lng"]))
        else:
            current = route_pts[0]

        drone_result = await conn.execute(select(drones).where(drones.c.id == drone_id))
        drone = drone_result.mappings().first()
        if not drone:
            continue

        speed_mps = float(drone.get("speed_mps") or settings.flight_simulation_speed_mps or 12.0)
        step_m = speed_mps * step_seconds
        idx = _nearest_index(route_pts, current)
        remaining_path = [current] + route_pts[idx:]
        next_pos, reached_end = _move_along_path(remaining_path, step_m)

        remaining_after = [next_pos] + route_pts[idx + 1 :]
        remaining_distance_m = _remaining_distance(remaining_after)
        eta_minutes = estimate_eta_minutes(remaining_distance_m, speed_mps)

        battery_now = int(drone.get("battery_pct") or 100)
        battery_drop = max(1, int(step_m / 3000))
        battery_next = max(0, battery_now - battery_drop)

        temp_c, humidity_pct = _random_env(str(order.get("cold_chain_type") or ""))
        telemetry_payload = {
            "drone_id": drone_id,
            "order_id": order["id"],
            "lat": next_pos[0],
            "lng": next_pos[1],
            "altitude_m": float(drone.get("altitude_m") or settings.flight_simulation_altitude_m),
            "speed_mps": speed_mps,
            "battery_pct": battery_next,
            "temperature_c": temp_c,
            "humidity_pct": humidity_pct,
            "recorded_at": datetime.utcnow(),
        }
        res = await conn.execute(insert(drone_telemetry).values(**telemetry_payload))
        telemetry_payload["id"] = res.lastrowid

        await conn.execute(
            update(drones)
            .where(drones.c.id == drone_id)
            .values(
                status="in_flight",
                lat=telemetry_payload["lat"],
                lng=telemetry_payload["lng"],
                altitude_m=telemetry_payload["altitude_m"],
                speed_mps=telemetry_payload["speed_mps"],
                battery_pct=telemetry_payload["battery_pct"],
                last_seen_at=telemetry_payload["recorded_at"],
            )
        )

        if order["status"] == "dispatched":
            await conn.execute(
                update(orders)
                .where(orders.c.id == order["id"])
                .values(status="in_transit", updated_at=datetime.utcnow())
            )

        await conn.execute(
            update(orders)
            .where(orders.c.id == order["id"])
            .values(eta_at=datetime.utcnow() + timedelta(minutes=int(eta_minutes)))
        )

        alert = await check_temperature(
            conn,
            int(order["id"]),
            str(order.get("cold_chain_type") or ""),
            float(temp_c),
        )

        telemetry_json = jsonable_encoder(telemetry_payload)
        alert_json = jsonable_encoder(alert) if alert else None

        await drone_hub.broadcast(
            "fleet",
            {"type": "telemetry", "drone_id": drone_id, "payload": telemetry_json},
        )
        await order_hub.broadcast(
            str(order["id"]),
            {"type": "tracking_update", "order_id": order["id"], "telemetry": telemetry_json, "alert": alert_json},
        )

        if reached_end:
            await _complete_delivery(conn, order, drone_id)

        moved += 1

    return moved


async def _auto_dispatch_loop() -> None:
    interval = max(5, int(settings.auto_dispatch_interval_sec))
    while True:
        try:
            async with engine.begin() as conn:
                await auto_dispatch_ready_orders(conn, limit=int(settings.auto_dispatch_batch))
        except asyncio.CancelledError:
            raise
        except Exception:
            pass
        await asyncio.sleep(interval)


async def _flight_sim_loop() -> None:
    interval = max(2, int(settings.flight_simulation_interval_sec))
    while True:
        try:
            async with engine.begin() as conn:
                await simulate_flights_once(conn)
        except asyncio.CancelledError:
            raise
        except Exception:
            pass
        await asyncio.sleep(interval)


async def _expire_orders_loop() -> None:
    interval = 60
    while True:
        try:
            async with engine.begin() as conn:
                # Find expired orders (created > 20 mins ago and still 'created')
                threshold = datetime.utcnow() - timedelta(minutes=20)
                expired_result = await conn.execute(
                    select(orders.c.id, orders.c.order_no)
                    .where(orders.c.status == "created", orders.c.created_at < threshold)
                )
                expired_orders = expired_result.mappings().all()

                for order in expired_orders:
                    order_id = order["id"]
                    # 1. Restore Stock
                    items_result = await conn.execute(
                        select(order_items.c.product_id, order_items.c.quantity)
                        .where(order_items.c.order_id == order_id)
                    )
                    items = items_result.mappings().all()
                    for item in items:
                        await conn.execute(
                            update(products)
                            .where(products.c.id == item["product_id"])
                            .values(stock=products.c.stock + item["quantity"])
                        )
                    
                    # 2. Update Status
                    await conn.execute(
                        update(orders)
                        .where(orders.c.id == order_id)
                        .values(status="cancelled", updated_at=datetime.utcnow())
                    )

                    # 3. Broadcast
                    await order_hub.broadcast(
                        str(order_id),
                        {"type": "status_update", "order_id": order_id, "status": "cancelled", "reason": "timeout"},
                    )
                    # Use blocking log or print for debug if needed, but here just broadcast
                    print(f"Order {order['order_no']} expired and cancelled.")

        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"Error in expire loop: {e}")
        await asyncio.sleep(interval)


def start_background_tasks(app) -> None:
    tasks: list[asyncio.Task] = []
    if settings.auto_dispatch_enabled:
        tasks.append(asyncio.create_task(_auto_dispatch_loop()))
    if settings.flight_simulation_enabled:
        tasks.append(asyncio.create_task(_flight_sim_loop()))
    
    # Always run expiration loop
    tasks.append(asyncio.create_task(_expire_orders_loop()))
    
    app.state.background_tasks = tasks


async def stop_background_tasks(app) -> None:
    tasks: list[asyncio.Task] = getattr(app.state, "background_tasks", [])
    if not tasks:
        return
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    app.state.background_tasks = []
