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
    return result.mappings().first()


async def assign_drone_for_order(
    conn: AsyncConnection,
    *,
    start_lat: float,
    start_lng: float,
    min_battery_pct: int = 20,
) -> dict | None:
    result = await conn.execute(
        select(drones)
        .where(drones.c.status == "idle", drones.c.battery_pct >= min_battery_pct)
        .with_for_update()
    )
    candidates = [dict(r) for r in result.mappings().all()]
    if not candidates:
        return None

    def score(d: dict) -> float:
        battery = float(d.get("battery_pct") or 0)
        if d.get("lat") is None or d.get("lng") is None:
            distance_m = 0.0
        else:
            distance_m = haversine_m(float(d["lat"]), float(d["lng"]), start_lat, start_lng)
        battery_penalty = (100.0 - battery) * 120.0
        return distance_m + battery_penalty

    selected = sorted(candidates, key=score)[0]
    await conn.execute(
        update(drones)
        .where(drones.c.id == selected["id"])
        .values(status="assigned", last_seen_at=datetime.utcnow())
    )
    result = await conn.execute(select(drones).where(drones.c.id == selected["id"]))
    return result.mappings().first()


async def update_drone_status(conn: AsyncConnection, drone_id: int, status: str) -> dict:
    await conn.execute(
        update(drones)
        .where(drones.c.id == drone_id)
        .values(status=status, last_seen_at=datetime.utcnow())
    )
    result = await conn.execute(select(drones).where(drones.c.id == drone_id))
    return result.mappings().first()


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
