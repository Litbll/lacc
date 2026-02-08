from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import route_points, routes
from app.utils.geo import estimate_eta_minutes, haversine_m, interpolate_points


async def create_route(
    conn: AsyncConnection,
    order_id: int,
    drone_id: int,
    start_lat: float,
    start_lng: float,
    dest_lat: float,
    dest_lng: float,
) -> dict:
    distance = haversine_m(start_lat, start_lng, dest_lat, dest_lng)
    steps = max(3, min(12, int(distance / 800)))
    points = interpolate_points(start_lat, start_lng, dest_lat, dest_lng, steps)
    route_payload = {
        "order_id": order_id,
        "drone_id": drone_id,
        "status": "planned",
        "total_distance_m": distance,
        "eta_minutes": estimate_eta_minutes(distance),
    }
    result = await conn.execute(insert(routes).values(**route_payload))
    route_id = result.lastrowid
    pts_payload = [{"route_id": route_id, "seq": idx + 1, "lat": pt[0], "lng": pt[1]} for idx, pt in enumerate(points)]
    if pts_payload:
        await conn.execute(insert(route_points).values(pts_payload))
    return {"id": route_id, **route_payload, "points": pts_payload}
