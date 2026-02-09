from datetime import datetime, timedelta

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import route_points, routes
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
) -> dict:
    distance = haversine_m(start_lat, start_lng, dest_lat, dest_lng)
    context = {
        "distance_m": distance,
        "cold_chain_type": cold_chain_type,
        "priority": priority,
    }
    adjust = suggest_route_adjustment(context)
    speed_mps = float(adjust.get("speed_mps") or 12.0)
    step_distance_m = float(adjust.get("step_distance_m") or 800.0)
    steps = max(3, min(14, int(distance / step_distance_m)))
    points = interpolate_points(start_lat, start_lng, dest_lat, dest_lng, steps)
    return {
        "distance_m": distance,
        "eta_minutes": estimate_eta_minutes(distance, speed_mps),
        "points": points,
        "ai_note": str(adjust.get("note") or ""),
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
    plan = _build_route_plan(
        start_lat,
        start_lng,
        dest_lat,
        dest_lng,
        cold_chain_type=cold_chain_type,
        priority=priority,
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
