from __future__ import annotations
import asyncio
import random
from datetime import datetime, timedelta
from sqlalchemy import desc, insert, select, update, func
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
def _find_next_waypoint_idx(points: list[tuple[float, float]], current: tuple[float, float]) -> int:
    if len(points) < 2:
        return 0
    best_idx = 0
    min_diff = float("inf")
    for i in range(len(points) - 1):
        A = points[i]
        B = points[i+1]
        dist_AC = haversine_m(A[0], A[1], current[0], current[1])
        dist_CB = haversine_m(current[0], current[1], B[0], B[1])
        dist_AB = haversine_m(A[0], A[1], B[0], B[1])
        # If current is exactly on the line segment AB, dist_AC + dist_CB == dist_AB
        diff = abs((dist_AC + dist_CB) - dist_AB)
        if diff < min_diff:
            min_diff = diff
            best_idx = i
        if diff < 1.0:  # Optimization for points clearly on the segment
            break
    return best_idx + 1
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
    # The drone status is managed by the main simulator loop.
    # The route status is also managed there.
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
    # 查找所有正在执行任务的飞机
    drone_result = await conn.execute(
        select(drones).where(drones.c.status == "in_flight")
    )
    active_drones = [dict(r) for r in drone_result.mappings().all()]
    if not active_drones:
        return 0

    moved = 0
    step_seconds = max(1, int(settings.flight_simulation_interval_sec))

    for drone in active_drones:
        drone_id = int(drone["id"])
        
        # 1. 查找该飞机当前执行的最老未完成路线
        route_result = await conn.execute(
            select(routes).where(routes.c.drone_id == drone_id, routes.c.status != "completed")
            .order_by(routes.c.id.asc())
            .limit(1)
        )
        route = route_result.mappings().first()
        if not route:
            # 没有可飞航线了，重置为 idle
            await conn.execute(update(drones).where(drones.c.id == drone_id).values(status="idle", battery_pct=100))
            continue

        # 2. 拿到物理轨迹
        pts_result = await conn.execute(
            select(route_points.c.seq, route_points.c.lat, route_points.c.lng)
            .where(route_points.c.route_id == route["id"])
            .order_by(route_points.c.seq)
        )
        pts_rows = pts_result.mappings().all()
        if not pts_rows:
            continue
        route_pts = [(float(p["lat"]), float(p["lng"])) for p in pts_rows]

        # 3. 拿到该飞机负责的处于在途阶段的订单
        orders_result = await conn.execute(
            select(orders).where(
                orders.c.drone_id == drone_id,
                orders.c.status.in_(["dispatched", "in_transit"])
            )
        )
        drone_orders = [dict(r) for r in orders_result.mappings().all()]

        # 获取上次保存位置
        telemetry_result = await conn.execute(
            select(drone_telemetry)
            .where(drone_telemetry.c.drone_id == drone_id)
            .order_by(desc(drone_telemetry.c.recorded_at))
            .limit(1)
        )
        last_telemetry = telemetry_result.mappings().first()
        if last_telemetry:
            current = (float(last_telemetry["lat"]), float(last_telemetry["lng"]))
        else:
            current = route_pts[0]

        speed_mps = float(drone.get("speed_mps") or settings.flight_simulation_speed_mps or 12.0)
        step_m = speed_mps * step_seconds
        idx = _find_next_waypoint_idx(route_pts, current)
        remaining_path = [current] + route_pts[idx:]
        next_pos, reached_end = _move_along_path(remaining_path, step_m)
        
        # 能耗计算与环境模拟
        battery_now = int(drone.get("battery_pct") or 100)
        battery_drop = max(1, int(step_m / 3000))
        battery_next = max(0, battery_now - battery_drop)
        
        cold_type = str(drone_orders[0].get("cold_chain_type") or "") if drone_orders else ""
        temp_c, humidity_pct = _random_env(cold_type)

        telemetry_payload = {
            "drone_id": drone_id,
            "order_id": drone_orders[0]["id"] if drone_orders else route["order_id"],
            "lat": next_pos[0],
            "lng": next_pos[1],
            "altitude_m": float(drone.get("altitude_m") or settings.flight_simulation_altitude_m),
            "speed_mps": speed_mps,
            "battery_pct": battery_next,
            "temperature_c": temp_c,
            "humidity_pct": humidity_pct,
            "recorded_at": datetime.utcnow(),
        }

        # 保存遥测数据并转播
        res = await conn.execute(insert(drone_telemetry).values(**telemetry_payload))
        telemetry_payload["id"] = res.lastrowid
        telemetry_json = jsonable_encoder(telemetry_payload)
        await drone_hub.broadcast("fleet", {"type": "telemetry", "drone_id": drone_id, "payload": telemetry_json})

        # 5. 到达终点处理 (返航降落)
        drone_status = "in_flight"
        sim_altitude = telemetry_payload["altitude_m"]
        if reached_end:
            # 标记同一批次(同物理轨迹)的 Route 记录为完成
            await conn.execute(
                update(routes).where(
                    routes.c.drone_id == drone_id, 
                    routes.c.status != "completed",
                    routes.c.total_distance_m == route["total_distance_m"]
                ).values(status="completed", updated_at=datetime.utcnow())
            )
            battery_next = 100 # 换满电
            
            # 判断是否还有积压排班
            pending = await conn.execute(select(func.count(routes.c.id)).where(routes.c.drone_id == drone_id, routes.c.status != "completed"))
            if pending.scalar() == 0:
                drone_status = "idle"
                sim_altitude = 0.0  # 自动降落，不再盘旋

        await conn.execute(
            update(drones).where(drones.c.id == drone_id).values(
                status=drone_status, lat=next_pos[0], lng=next_pos[1],
                altitude_m=sim_altitude, speed_mps=speed_mps if drone_status != "idle" else 0.0,
                battery_pct=battery_next, last_seen_at=telemetry_payload["recorded_at"],
            )
        )

        # 6. 处理在途订单的动态 ETA 与到达卸货
        for order in drone_orders:
            dist_to_dest = haversine_m(next_pos[0], next_pos[1], float(order["ship_lat"]), float(order["ship_lng"]))
            if dist_to_dest < 50:
                # 距离订单目的地小于50m，自动卸单拍照
                await _complete_delivery(conn, order, drone_id)
            else:
                # 还在途
                if order["status"] == "dispatched":
                    await conn.execute(
                        update(orders).where(orders.c.id == order["id"]).values(status="in_transit", updated_at=datetime.utcnow())
                    )
                
                # 更新倒推 ETA
                remaining_after_node = [next_pos] + route_pts[idx:]
                dest_pt = (float(order["ship_lat"]), float(order["ship_lng"]))
                dest_next_idx = _find_next_waypoint_idx(remaining_after_node, dest_pt)
                path_to_dest = remaining_after_node[:dest_next_idx] + [dest_pt]
                dist_to_dest_along_path = _remaining_distance(path_to_dest)
                eta_minutes = estimate_eta_minutes(dist_to_dest_along_path, speed_mps)
                
                await conn.execute(
                    update(orders).where(orders.c.id == order["id"])
                    .values(eta_at=datetime.utcnow() + timedelta(minutes=int(eta_minutes)))
                )
                
                # 模拟温湿度异常并发放给终端
                alert = await check_temperature(conn, int(order["id"]), str(order.get("cold_chain_type") or ""), float(temp_c))
                alert_json = jsonable_encoder(alert) if alert else None
                await order_hub.broadcast(
                    str(order["id"]),
                    {"type": "tracking_update", "order_id": order["id"], "telemetry": telemetry_json, "alert": alert_json},
                )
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
                threshold = datetime.utcnow() - timedelta(minutes=20)
                expired_result = await conn.execute(
                    select(orders.c.id, orders.c.order_no)
                    .where(orders.c.status == "created", orders.c.created_at < threshold)
                )
                expired_orders = expired_result.mappings().all()
                for order in expired_orders:
                    order_id = order["id"]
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
                    await conn.execute(
                        update(orders)
                        .where(orders.c.id == order_id)
                        .values(status="cancelled", updated_at=datetime.utcnow())
                    )
                    await order_hub.broadcast(
                        str(order_id),
                        {"type": "status_update", "order_id": order_id, "status": "cancelled", "reason": "timeout"},
                    )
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
