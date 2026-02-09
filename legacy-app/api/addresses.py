from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import insert, select, update, delete
from sqlalchemy.ext.asyncio import AsyncConnection
from typing import List, Optional
from datetime import datetime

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
    tag: Optional[str] = None
    is_default: bool = False


class AddressUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    detail: Optional[str] = None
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
async def get_addresses(conn: AsyncConnection = Depends(get_db)) -> dict:
    """获取当前用户的所有地址"""
    result = await conn.execute(
        select(addresses).order_by(addresses.c.is_default.desc(), addresses.c.created_at.desc())
    )
    rows = result.mappings().all()
    return {"ok": True, "data": [jsonable_encoder(dict(row)) for row in rows]}


@router.post("", response_model=dict)
async def create_address(payload: AddressCreate, conn: AsyncConnection = Depends(get_db)) -> dict:
    """创建新地址"""
    # 如果设为默认地址，先将其他地址设为非默认
    if payload.is_default:
        await conn.execute(
            update(addresses).where(addresses.c.is_default == "Y").values(is_default="N")
        )
    
    res = await conn.execute(
        insert(addresses).values(
            user_id=1,  # TODO: 从token获取当前用户ID
            name=payload.name,
            phone=payload.phone,
            province=payload.province,
            city=payload.city,
            district=payload.district,
            detail=payload.detail,
            lat=36.65,  # 默认济南坐标
            lng=117.0,
            is_default="Y" if payload.is_default else "N",
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
    )
    address_id = res.lastrowid
    
    # 返回创建的地址
    result = await conn.execute(select(addresses).where(addresses.c.id == address_id))
    row = result.mappings().first()
    return {"ok": True, "data": jsonable_encoder(dict(row))}


@router.put("/{address_id}", response_model=dict)
async def update_address(
    address_id: int, 
    payload: AddressUpdate, 
    conn: AsyncConnection = Depends(get_db)
) -> dict:
    """更新地址"""
    # 检查地址是否存在
    result = await conn.execute(select(addresses).where(addresses.c.id == address_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="Address not found")
    
    # 如果设为默认地址，先将其他地址设为非默认
    if payload.is_default:
        await conn.execute(
            update(addresses).where(addresses.c.is_default == "Y").values(is_default="N")
        )
    
    # 构建更新数据
    update_data = {}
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
    if payload.is_default is not None:
        update_data["is_default"] = "Y" if payload.is_default else "N"
    
    if update_data:
        update_data["updated_at"] = datetime.now()
        await conn.execute(
            update(addresses).where(addresses.c.id == address_id).values(**update_data)
        )
    
    # 返回更新后的地址
    result = await conn.execute(select(addresses).where(addresses.c.id == address_id))
    row = result.mappings().first()
    return {"ok": True, "data": jsonable_encoder(dict(row))}


@router.delete("/{address_id}", response_model=dict)
async def delete_address(address_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    """删除地址"""
    # 检查地址是否存在
    result = await conn.execute(select(addresses).where(addresses.c.id == address_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="Address not found")
    
    await conn.execute(delete(addresses).where(addresses.c.id == address_id))
    return {"ok": True, "message": "Address deleted successfully"}


@router.post("/{address_id}/set-default", response_model=dict)
async def set_default_address(address_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    """设置默认地址"""
    # 检查地址是否存在
    result = await conn.execute(select(addresses).where(addresses.c.id == address_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="Address not found")
    
    # 先将所有地址设为非默认
    await conn.execute(
        update(addresses).where(addresses.c.is_default == "Y").values(is_default="N")
    )
    
    # 设置指定地址为默认
    await conn.execute(
        update(addresses)
        .where(addresses.c.id == address_id)
        .values(is_default="Y", updated_at=datetime.now())
    )
    
    # 返回更新后的地址
    result = await conn.execute(select(addresses).where(addresses.c.id == address_id))
    row = result.mappings().first()
    return {"ok": True, "data": jsonable_encoder(dict(row))}
