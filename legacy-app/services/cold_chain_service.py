from datetime import datetime

from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import cold_chain_alerts

COLD_CHAIN_RANGES = {
    "chilled": (0.0, 8.0),
    "frozen": (-10.0, -1.0),
}


async def check_temperature(
    conn: AsyncConnection,
    order_id: int,
    cold_chain_type: str,
    temperature_c: float,
) -> dict | None:
    min_temp, max_temp = COLD_CHAIN_RANGES.get(cold_chain_type, (0.0, 8.0))
    if min_temp <= temperature_c <= max_temp:
        return None
    payload = {
        "order_id": order_id,
        "temperature_c": temperature_c,
        "min_temp": min_temp,
        "max_temp": max_temp,
        "message": f"Temperature {temperature_c}C out of range ({min_temp}C - {max_temp}C)",
        "resolved_at": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = await conn.execute(insert(cold_chain_alerts).values(**payload))
    alert_id = result.lastrowid
    return {"id": alert_id, **payload}
