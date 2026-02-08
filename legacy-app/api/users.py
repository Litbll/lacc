from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.session import get_db
from app.db.tables import users

router = APIRouter(prefix="/users")


class UserCreate(BaseModel):
    name: str
    phone: str
    email: str | None = None


@router.post("")
async def create_user(payload: UserCreate, conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(select(users.c.id).where(users.c.phone == payload.phone))
    if result.first():
        raise HTTPException(status_code=409, detail="User already exists")
    res = await conn.execute(
        insert(users).values(
            name=payload.name,
            phone=payload.phone,
            email=payload.email,
            hashed_password=None,
            is_active=True,
        )
    )
    user_id = res.lastrowid
    result = await conn.execute(select(users).where(users.c.id == user_id))
    user = result.mappings().first()
    return {"ok": True, "data": jsonable_encoder(user)}


@router.get("/{user_id}")
async def get_user(user_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(select(users).where(users.c.id == user_id))
    user = result.mappings().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"ok": True, "data": jsonable_encoder(user)}
