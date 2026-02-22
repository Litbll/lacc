from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import insert, select, update, delete
from sqlalchemy.ext.asyncio import AsyncConnection
from typing import Any, List, Optional
from datetime import datetime
from app.core.security import get_current_user
from app.db.session import get_db
from app.db.tables import addresses
router = APIRouter(prefix="/addresses")
class AddressCreate(BaseModel):
    name: str
    phone: str
    province: str = "山东省"
    city: str
    district: str
    detail: str
    lat: float | None = None
    lng: float | None = None
    tag: Optional[str] = None
    is_default: bool = False
class AddressUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    detail: Optional[str] = None
    lat: float | None = None
    lng: float | None = None
    tag: Optional[str] = None
    is_default: Optional[bool] = None
class AddressOut(BaseModel):
    id: int
    user_id: int
    name: str
    phone: str
    province: str
    city: str
    district: str
    detail: str
    tag: Optional[str]
    is_default: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    class Config:
        from_attributes = True
@router.get("", response_model=dict)
async def get_addresses(
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    """获取当前用户的所有地址"""
    result = await conn.execute(
        select(addresses)
        .where(addresses.c.user_id == int(user["id"]))
        .order_by(addresses.c.is_default.desc(), addresses.c.created_at.desc())
    )
    rows = result.mappings().all()
    return {"ok": True, "data": [jsonable_encoder(dict(row)) for row in rows]}
@router.post("", response_model=dict)
async def create_address(
    payload: AddressCreate,
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    """Create address."""
    if payload.is_default:
        await conn.execute(
            update(addresses)
            .where(addresses.c.user_id == int(user["id"]), addresses.c.is_default == "Y")
            .values(is_default="N")
        )
    lat = payload.lat if payload.lat is not None else 36.65
    lng = payload.lng if payload.lng is not None else 117.0
    res = await conn.execute(
        insert(addresses).values(
            user_id=int(user["id"]),
            name=payload.name,
            phone=payload.phone,
            province=payload.province,
            city=payload.city,
            district=payload.district,
            detail=payload.detail,
            tag=payload.tag,
            lat=lat,
            lng=lng,
            is_default="Y" if payload.is_default else "N",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
    )
    address_id = res.lastrowid
    result = await conn.execute(
        select(addresses).where(addresses.c.id == address_id, addresses.c.user_id == int(user["id"]))
    )
    row = result.mappings().first()
    if not row:
         raise HTTPException(status_code=500, detail="地址创建成功但在读取时失败")
    return {"ok": True, "data": jsonable_encoder(dict(row))}
@router.put("/{address_id}", response_model=dict)
async def update_address(
    address_id: int,
    payload: AddressUpdate,
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    """Update address."""
    result = await conn.execute(
        select(addresses).where(addresses.c.id == address_id, addresses.c.user_id == int(user["id"]))
    )
    if not result.first():
        raise HTTPException(status_code=404, detail="地址不存在")
    if payload.is_default:
        await conn.execute(
            update(addresses)
            .where(addresses.c.user_id == int(user["id"]), addresses.c.is_default == "Y")
            .values(is_default="N")
        )
    update_data: dict[str, Any] = {}
    if payload.name is not None:
        update_data["name"] = payload.name
    if payload.phone is not None:
        update_data["phone"] = payload.phone
    if payload.province is not None:
        update_data["province"] = payload.province
    if payload.city is not None:
        update_data["city"] = payload.city
    if payload.district is not None:
        update_data["district"] = payload.district
    if payload.detail is not None:
        update_data["detail"] = payload.detail
    if payload.tag is not None:
        update_data["tag"] = payload.tag
    if payload.lat is not None:
        update_data["lat"] = payload.lat
    if payload.lng is not None:
        update_data["lng"] = payload.lng
    if payload.is_default is not None:
        update_data["is_default"] = "Y" if payload.is_default else "N"
    if update_data:
        update_data["updated_at"] = datetime.utcnow()
        await conn.execute(
            update(addresses).where(addresses.c.id == address_id).values(**update_data)
        )
    result = await conn.execute(
        select(addresses).where(addresses.c.id == address_id, addresses.c.user_id == int(user["id"]))
    )
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="地址更新成功数据重新读取失败")
    return {"ok": True, "data": jsonable_encoder(dict(row))}
@router.delete("/{address_id}", response_model=dict)
async def delete_address(
    address_id: int,
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    """删除地址"""
    result = await conn.execute(select(addresses).where(addresses.c.id == address_id, addresses.c.user_id == int(user["id"])))
    if not result.first():
        raise HTTPException(status_code=404, detail="地址不存在")
    await conn.execute(delete(addresses).where(addresses.c.id == address_id))
    return {"ok": True, "message": "Address deleted successfully"}
@router.post("/{address_id}/set-default", response_model=dict)
async def set_default_address(
    address_id: int,
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    """Set default address."""
    result = await conn.execute(
        select(addresses).where(addresses.c.id == address_id, addresses.c.user_id == int(user["id"]))
    )
    if not result.first():
        raise HTTPException(status_code=404, detail="地址不存在")
    await conn.execute(
        update(addresses)
        .where(addresses.c.user_id == int(user["id"]), addresses.c.is_default == "Y")
        .values(is_default="N")
    )
    await conn.execute(
        update(addresses)
        .where(addresses.c.id == address_id)
        .values(is_default="Y", updated_at=datetime.utcnow())
    )
    result = await conn.execute(
        select(addresses).where(addresses.c.id == address_id, addresses.c.user_id == int(user["id"]))
    )
    row = result.mappings().first()
    if not row:
         raise HTTPException(status_code=404, detail="设为默认地址成功但在读取时找不到了")
    return {"ok": True, "data": jsonable_encoder(dict(row))}
