from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import appointment_slots


async def get_slots(conn: AsyncConnection, date_value: datetime) -> list[dict]:
    result = await conn.execute(
        select(appointment_slots).where(appointment_slots.c.slot_date == date_value.date())
    )
    return result.mappings().all()


async def reserve_slot(conn: AsyncConnection, slot_id: int) -> dict:
    result = await conn.execute(
        select(appointment_slots).where(appointment_slots.c.id == slot_id).with_for_update()
    )
    slot = result.mappings().first()
    if not slot:
        raise ValueError("slot_not_found")
    if slot["remaining"] <= 0:
        raise ValueError("slot_full")
    await conn.execute(
        update(appointment_slots)
        .where(appointment_slots.c.id == slot_id)
        .values(remaining=slot["remaining"] - 1)
    )
    result = await conn.execute(select(appointment_slots).where(appointment_slots.c.id == slot_id))
    return result.mappings().first()
