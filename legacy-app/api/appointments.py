from datetime import datetime

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.session import get_db
from app.services.appointment_service import get_slots

router = APIRouter(prefix="/appointments")


@router.get("/available")
async def available_slots(date: str | None = None, conn: AsyncConnection = Depends(get_db)) -> dict:
    date_value = datetime.utcnow() if not date else datetime.strptime(date, "%Y-%m-%d")
    slots = await get_slots(conn, date_value)
    return {"ok": True, "data": jsonable_encoder({"date": date_value.date(), "slots": slots})}
