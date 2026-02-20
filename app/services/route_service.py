from datetime import datetime, timedelta

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import route_points, routes, drones, order_items, products, route_orders
from app.services.advanced_route_planner import calculate_advanced_route, RouteContext
from app.utils.geo import estimate_eta_minutes, haversine_m, interpolate_points
from app.services.route_ai import suggest_route_adjustment


def _build_route_plan(
    start_lat: float,
    start_lng: float,
    dest_lat: float,
    dest_lng: float,
    *,
    cold_chain_type: str | None = None,
    priority: str | None = None,
    override_speed_mps: float | None = None,
    override_step_distance_m: float | None = None,
    ai_note: str | None = None,
) -> dict:
    distance = haversine_m(start_lat, start_lng, dest_lat, dest_lng)
    context = {
        "distance_m": distance,
        "cold_chain_type": cold_chain_type,
        "priority": priority,
    }
    adjust = suggest_route_adjustment(context)
    speed_mps = override_speed_mps or float(adjust.get("speed_mps") or 12.0)
    step_distance_m = override_step_distance_m or float(adjust.get("step_distance_m") or 800.0)
    steps = max(3, min(14, int(distance / step_distance_m)))
    points = interpolate_points(start_lat, start_lng, dest_lat, dest_lng, steps)
    return {
        "distance_m": distance,
        "eta_minutes": estimate_eta_minutes(distance, speed_mps),
        "points": points,
        "ai_note": ai_note or str(adjust.get("note") or ""),
    }


async def create_route(
    conn: AsyncConnection,
    order_id: int,
    drone_id: int,
    start_lat: float,
    start_lng: float,
    dest_lat: float,
    dest_lng: float,
    *,
    cold_chain_type: str | None = None,
    priority: str | None = None,
) -> dict:
    # --- Advanced Algorithm Integration ---
    # 1. Fetch Drone Info
    drone_res = await conn.execute(select(drones).where(drones.c.id == drone_id))
    drone = drone_res.mappings().first()
    
    # 2. Fetch Order Weight
    # Sum up (quantity * weight) for all items in the order
    weight_res = await conn.execute(
        select(order_items.c.quantity, products.c.weight)
        .select_from(order_items.join(products, order_items.c.product_id == products.c.id))
        .where(order_items.c.order_id == order_id)
    )
    total_weight = 0.0
    for row in weight_res:
        qty = row[0]
        # Handle case where weight might be NULL if join fails or schema mismatch
        w = row[1] if row[1] is not None else 0.5 
        total_weight += qty * w

    # 3. Calculate Advanced Params
    adv_params = {}
    if drone:
        ctx = RouteContext(
            start_lat=start_lat,
            start_lng=start_lng,
            end_lat=dest_lat,
            end_lng=dest_lng,
            drone_battery_pct=drone["battery_pct"],
            drone_capacity_kg=drone["payload_capacity_kg"],
            drone_speed_mps=drone.get("speed_mps") or 12.0,
            cargo_weight_kg=total_weight,
            cold_chain_type=cold_chain_type,
            priority=priority,
        )
        adv_params = calculate_advanced_route(ctx)

    plan = _build_route_plan(
        start_lat,
        start_lng,
        dest_lat,
        dest_lng,
        cold_chain_type=cold_chain_type,
        priority=priority,
        override_speed_mps=adv_params.get("speed_mps"),
        override_step_distance_m=adv_params.get("step_distance_m"),
        ai_note=adv_params.get("note"),
    )
    route_payload = {
        "order_id": order_id,
        "drone_id": drone_id,
        "status": "planned",
        "total_distance_m": plan["distance_m"],
        "eta_minutes": plan["eta_minutes"],
        "updated_at": datetime.utcnow(),
    }
    result = await conn.execute(insert(routes).values(**route_payload))
    route_id = result.lastrowid
    pts_payload = [
        {"route_id": route_id, "seq": idx + 1, "lat": pt[0], "lng": pt[1]} for idx, pt in enumerate(plan["points"])
    ]
    if pts_payload:
        await conn.execute(insert(route_points).values(pts_payload))
    return {"id": route_id, **route_payload, "points": pts_payload, "ai_note": plan["ai_note"]}


async def upsert_route(
    conn: AsyncConnection,
    *,
    order_id: int,
    drone_id: int,
    start_lat: float,
    start_lng: float,
    dest_lat: float,
    dest_lng: float,
    cold_chain_type: str | None = None,
    priority: str | None = None,
) -> dict:
    plan = _build_route_plan(
        start_lat,
        start_lng,
        dest_lat,
        dest_lng,
        cold_chain_type=cold_chain_type,
        priority=priority,
    )
    result = await conn.execute(select(routes).where(routes.c.order_id == order_id).limit(1))
    existing = result.mappings().first()
    now = datetime.utcnow()
    if existing:
        await conn.execute(
            update(routes)
            .where(routes.c.id == existing["id"])
            .values(
                drone_id=drone_id,
                status="replanned",
                total_distance_m=plan["distance_m"],
                eta_minutes=plan["eta_minutes"],
                updated_at=now,
            )
        )
        await conn.execute(delete(route_points).where(route_points.c.route_id == existing["id"]))
        route_id = existing["id"]
    else:
        route_id = (
            await conn.execute(
                insert(routes).values(
                    order_id=order_id,
                    drone_id=drone_id,
                    status="planned",
                    total_distance_m=plan["distance_m"],
                    eta_minutes=plan["eta_minutes"],
                    created_at=now,
                    updated_at=now,
                )
            )
        ).lastrowid

    pts_payload = [
        {"route_id": route_id, "seq": idx + 1, "lat": pt[0], "lng": pt[1]} for idx, pt in enumerate(plan["points"])
    ]
    if pts_payload:
        await conn.execute(insert(route_points).values(pts_payload))

    eta_at = now + timedelta(minutes=int(plan["eta_minutes"]))
    return {
        "id": route_id,
        "order_id": order_id,
        "drone_id": drone_id,
        "status": "replanned" if existing else "planned",
        "total_distance_m": plan["distance_m"],
        "eta_minutes": plan["eta_minutes"],
        "eta_at": eta_at,
        "points": pts_payload,
        "ai_note": plan["ai_note"],
    }


def _build_multi_stop_route_plan(
    start_lat: float,
    start_lng: float,
    stops: list[dict],  # [{"lat": ..., "lng": ...}, ...]
    *,
    speed_mps: float = 12.0,
) -> dict:
    total_distance = 0.0
    all_points = []
    
    current_lat, current_lng = start_lat, start_lng
    
    # Simple Greedy TSP (Nearest Neighbor) or just follow order sequence
    for stop in stops:
        dist = haversine_m(current_lat, current_lng, stop["lat"], stop["lng"])
        total_distance += dist
        
        # Interpolate points for this segment
        segment_points = interpolate_points(
            current_lat, current_lng, stop["lat"], stop["lng"], 
            steps=max(2, int(dist / 800.0))
        )
        all_points.extend(segment_points)
        
        current_lat, current_lng = stop["lat"], stop["lng"]

    # Simple ETA calc
    eta_minutes = estimate_eta_minutes(total_distance, speed_mps)
    # Add buffer for landing/takeoff per stop (e.g. 2 mins per stop)
    eta_minutes += len(stops) * 2

    return {
        "distance_m": total_distance,
        "eta_minutes": eta_minutes,
        "points": all_points,
    }


async def create_batch_route(
    conn: AsyncConnection,
    order_ids: list[int],
    drone_id: int,
    start_lat: float,
    start_lng: float,
    stops: list[dict], # [{"lat": ..., "lng": ..., "order_id": ...}]
) -> dict:
    # 1. Fetch Drone (for speed)
    drone_res = await conn.execute(select(drones).where(drones.c.id == drone_id))
    drone = drone_res.mappings().first()
    speed = drone.get("speed_mps") or 12.0 if drone else 12.0

    # 2. Build Plan
    plan = _build_multi_stop_route_plan(start_lat, start_lng, stops, speed_mps=speed)
    
    # 3. Insert Route
    # Use first order_id as primary for compatibility.
    # Note: caller must ensure order_ids is not empty.
    primary_order_id = order_ids[0] if order_ids else 0
    
    now = datetime.utcnow()
    # status="planned"
    route_payload = {
        "order_id": primary_order_id,
        "drone_id": drone_id,
        "status": "planned",
        "total_distance_m": plan["distance_m"],
        "eta_minutes": plan["eta_minutes"],
        "updated_at": now,
        "created_at": now,
    }
    result = await conn.execute(insert(routes).values(**route_payload))
    route_id = result.lastrowid
    
    # 4. Insert Route Points
    pts_payload = [
        {"route_id": route_id, "seq": idx + 1, "lat": pt[0], "lng": pt[1]} 
        for idx, pt in enumerate(plan["points"])
    ]
    if pts_payload:
        await conn.execute(insert(route_points).values(pts_payload))

    # 5. Insert Route Orders relation
    ro_payload = []
    for idx, oid in enumerate(order_ids):
        ro_payload.append({
            "route_id": route_id,
            "order_id": oid,
            "seq": idx + 1
        })
    if ro_payload:
        await conn.execute(insert(route_orders).values(ro_payload))
        
    return {"id": route_id, **route_payload, "points": pts_payload, "order_ids": order_ids}

