from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import create_access_token, get_current_admin, verify_password
from app.db.session import get_db
from app.db.tables import admin_accounts
from app.schemas.auth import AdminLoginRequest

router = APIRouter(prefix="/auth", tags=["auth"])


def public_admin(admin: dict) -> dict:
    return {
        "id": admin["id"],
        "username": admin["username"],
        "display_name": admin["display_name"],
        "role": admin["role"],
        "is_active": admin["is_active"],
        "last_login_at": admin.get("last_login_at"),
        "created_at": admin["created_at"],
        "updated_at": admin["updated_at"],
    }


@router.post("/login")
async def login(payload: AdminLoginRequest, conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(select(admin_accounts).where(admin_accounts.c.username == payload.username))
    admin = result.mappings().first()
    if not admin or not admin["is_active"]:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(payload.password, admin["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    await conn.execute(
        update(admin_accounts)
        .where(admin_accounts.c.id == admin["id"])
        .values(last_login_at=datetime.utcnow())
    )
    result = await conn.execute(select(admin_accounts).where(admin_accounts.c.id == admin["id"]))
    admin = result.mappings().first()

    token = create_access_token(subject=str(admin["id"]))
    return {
        "access_token": token,
        "token_type": "bearer",
        "account": jsonable_encoder(public_admin(admin)),
    }


@router.get("/me")
async def me(admin: dict = Depends(get_current_admin)) -> dict:
    return {"ok": True, "data": jsonable_encoder(public_admin(admin))}
