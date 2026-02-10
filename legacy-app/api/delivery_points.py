from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import desc, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.rbac import require_permissions
from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import delivery_points

router = APIRouter(prefix="/delivery-points", tags=["delivery_points"])


class DeliveryPointCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    address: str = Field(..., min_length=1, max_length=255)
    lat: float
    lng: float
    capacity: int = 0
    temperature_min: float = 0.0
    temperature_max: float = 8.0
    status: str = "active"


class DeliveryPointUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    address: str | None = Field(None, min_length=1, max_length=255)
    lat: float | None = None
    lng: float | None = None
    capacity: int | None = None
    temperature_min: float | None = None
    temperature_max: float | None = None
    status: str | None = None


@router.get("/list")
async def list_delivery_points(
    status: str | None = None,
    limit: int = 100,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["delivery-point:manage"])),
) -> dict:
    query = select(delivery_points)
    if status:
        query = query.where(delivery_points.c.status == status)
    result = await conn.execute(query.order_by(desc(delivery_points.c.updated_at)).offset(offset).limit(limit))
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}


@router.get("/{point_id}")
async def get_delivery_point(
    point_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["delivery-point:manage"])),
) -> dict:
    result = await conn.execute(select(delivery_points).where(delivery_points.c.id == point_id))
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Delivery point not found")
    return {"ok": True, "data": jsonable_encoder(row)}


@router.post("/create")
async def create_delivery_point(
    payload: DeliveryPointCreate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["delivery-point:manage"])),
) -> dict:
    now = datetime.utcnow()
    res = await conn.execute(
        insert(delivery_points).values(
            name=payload.name,
            address=payload.address,
            lat=payload.lat,
            lng=payload.lng,
            capacity=payload.capacity,
            temperature_min=payload.temperature_min,
            temperature_max=payload.temperature_max,
            status=payload.status,
            created_at=now,
            updated_at=now,
        )
    )
    point_id = res.lastrowid
    result = await conn.execute(select(delivery_points).where(delivery_points.c.id == point_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}


@router.patch("/{point_id}")
async def update_delivery_point(
    point_id: int,
    payload: DeliveryPointUpdate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["delivery-point:manage"])),
) -> dict:
    result = await conn.execute(select(delivery_points.c.id).where(delivery_points.c.id == point_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="Delivery point not found")

    values = payload.model_dump(exclude_none=True)
    if values:
        values["updated_at"] = datetime.utcnow()
        await conn.execute(update(delivery_points).where(delivery_points.c.id == point_id).values(**values))
    result = await conn.execute(select(delivery_points).where(delivery_points.c.id == point_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}
