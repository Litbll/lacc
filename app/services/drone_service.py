from datetime import datetime
from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.tables import drone_telemetry, drones
from app.utils.geo import haversine_m
async def assign_drone(conn: AsyncConnection) -> dict | None:
    result = await conn.execute(
        select(drones)
        .where(drones.c.status == "idle")
        .order_by(drones.c.battery_pct.desc())
        .limit(1)
        .with_for_update()
    )
    drone = result.mappings().first()
    if not drone:
        return None
    await conn.execute(
        update(drones)
        .where(drones.c.id == drone["id"])
        .values(status="assigned", last_seen_at=datetime.utcnow())
    )
    result = await conn.execute(select(drones).where(drones.c.id == drone["id"]))
    row = result.mappings().first()
    return dict(row) if row else None
async def assign_drone_for_order(
    conn: AsyncConnection,
    *,
    start_lat: float,
    start_lng: float,
    min_battery_pct: int = 30,  
) -> dict | None:
    result = await conn.execute(
        select(drones)
        .where(
            drones.c.status == "idle", 
            drones.c.battery_pct >= min_battery_pct,
            drones.c.lat.is_not(None),
            drones.c.lng.is_not(None)
        )
        .with_for_update()
    )
    candidates = [dict(r) for r in result.mappings().all()]
    if not candidates:
        return None
    def calculate_cost(d: dict) -> float:
        dist_m = haversine_m(float(d["lat"]), float(d["lng"]), start_lat, start_lng)
        battery = float(d.get("battery_pct") or 0)
        battery_shortfall = max(0, 100.0 - battery)
        battery_penalty = (battery_shortfall ** 1.5) * 50.0 
        return dist_m + battery_penalty
    candidates.sort(key=calculate_cost)
    selected = candidates[0]
    await conn.execute(
        update(drones)
        .where(drones.c.id == selected["id"])
        .values(status="assigned", last_seen_at=datetime.utcnow())
    )
    result = await conn.execute(select(drones).where(drones.c.id == selected["id"]))
    row = result.mappings().first()
    return dict(row) if row else None
async def update_drone_status(conn: AsyncConnection, drone_id: int, status: str) -> dict:
    await conn.execute(
        update(drones)
        .where(drones.c.id == drone_id)
        .values(status=status, last_seen_at=datetime.utcnow())
    )
    result = await conn.execute(select(drones).where(drones.c.id == drone_id))
    row = result.mappings().first()
    return dict(row) if row else {}
async def create_telemetry(
    conn: AsyncConnection,
    drone_id: int,
    order_id: int | None,
    payload: dict,
) -> dict:
    telemetry_payload = {
        "drone_id": drone_id,
        "order_id": order_id,
        "lat": payload["lat"],
        "lng": payload["lng"],
        "altitude_m": payload["altitude_m"],
        "speed_mps": payload["speed_mps"],
        "battery_pct": payload["battery_pct"],
        "temperature_c": payload["temperature_c"],
        "humidity_pct": payload["humidity_pct"],
        "recorded_at": payload["recorded_at"],
    }
    result = await conn.execute(insert(drone_telemetry).values(**telemetry_payload))
    telemetry_id = result.lastrowid
    drone_update = {
        "lat": payload["lat"],
        "lng": payload["lng"],
        "altitude_m": payload["altitude_m"],
        "speed_mps": payload["speed_mps"],
        "battery_pct": payload["battery_pct"],
        "last_seen_at": payload["recorded_at"],
    }
    await conn.execute(update(drones).where(drones.c.id == drone_id).values(**drone_update))
    return {"id": telemetry_id, **telemetry_payload}
