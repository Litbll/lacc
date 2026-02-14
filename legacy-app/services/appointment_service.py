from datetime import datetime, time

from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import appointment_slots

DEFAULT_SLOT_CAPACITY = 20
DEFAULT_SLOTS: list[tuple[time, time, str]] = [
    (time(9, 0), time(11, 0), "Y"),
    (time(11, 0), time(13, 0), "N"),
    (time(13, 0), time(15, 0), "N"),
    (time(15, 0), time(17, 0), "N"),
    (time(17, 0), time(19, 0), "N"),
]


async def _ensure_default_slots(conn: AsyncConnection, date_value: datetime) -> None:
    existing = await conn.execute(
        select(appointment_slots.c.id).where(appointment_slots.c.slot_date == date_value.date()).limit(1)
    )
    if existing.scalar() is not None:
        return

    now = datetime.utcnow()
    payload = []
    for start_t, end_t, recommended in DEFAULT_SLOTS:
        payload.append(
            {
                "slot_date": date_value.date(),
                "start_time": datetime.combine(date_value.date(), start_t),
                "end_time": datetime.combine(date_value.date(), end_t),
                "capacity": DEFAULT_SLOT_CAPACITY,
                "remaining": DEFAULT_SLOT_CAPACITY,
                "recommended": recommended,
                "created_at": now,
                "updated_at": now,
            }
        )

    try:
        await conn.execute(insert(appointment_slots).values(payload))
    except Exception:
        # Ignore race/duplicate inserts; the caller will re-read.
        return


async def get_slots(conn: AsyncConnection, date_value: datetime) -> list[dict]:
    result = await conn.execute(
        select(appointment_slots)
        .where(appointment_slots.c.slot_date == date_value.date())
        .order_by(appointment_slots.c.start_time.asc())
    )
    slots = result.mappings().all()
    if slots:
        return slots

    await _ensure_default_slots(conn, date_value)
    result = await conn.execute(
        select(appointment_slots)
        .where(appointment_slots.c.slot_date == date_value.date())
        .order_by(appointment_slots.c.start_time.asc())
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
