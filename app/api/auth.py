from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.core.security import (
    create_access_token,
    get_current_admin,
    get_current_user,
    hash_password,
    verify_password,
)
from app.core.rbac import get_admin_permissions, get_admin_role_codes
from app.db.session import get_db
from app.db.tables import admin_accounts, users
from app.schemas.auth import AdminLoginRequest
router = APIRouter(prefix="/auth", tags=["auth"])
async def public_admin(admin: dict, conn: AsyncConnection) -> dict:
    admin_id = int(admin["id"])
    role_codes = await get_admin_role_codes(admin_id, conn)
    perm_codes = await get_admin_permissions(admin_id, conn)
    if not role_codes and not perm_codes and admin.get("role") == "admin":
        role_codes = ["super_admin"]
        perm_codes = ["*"]
    return {
        "id": admin["id"],
        "username": admin["username"],
        "display_name": admin["display_name"],
        "role": admin["role"],
        "role_codes": role_codes,
        "permissions": perm_codes,
        "is_active": admin["is_active"],
        "last_login_at": admin.get("last_login_at"),
        "created_at": admin["created_at"],
        "updated_at": admin["updated_at"],
    }
def public_user(user: dict) -> dict:
    return {
        "id": user["id"],
        "name": user["name"],
        "phone": user["phone"],
        "email": user.get("email"),
        "is_active": user["is_active"],
        "created_at": user["created_at"],
        "updated_at": user["updated_at"],
    }
class UserRegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=64)
    phone: str = Field(..., min_length=6, max_length=32)
    password: str = Field(..., min_length=6, max_length=64)
    email: str | None = Field(None, max_length=128)
class UserLoginRequest(BaseModel):
    phone: str = Field(..., min_length=6, max_length=32)
    password: str = Field(..., min_length=6, max_length=64)
@router.post("/login")
async def login(payload: AdminLoginRequest, conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(select(admin_accounts).where(admin_accounts.c.username == payload.username))
    admin = result.mappings().first()
    if not admin or not admin["is_active"]:
        raise HTTPException(status_code=401, detail="证明凭据无效")
    if not verify_password(payload.password, admin["hashed_password"]):
        raise HTTPException(status_code=401, detail="证明凭据无效")
    await conn.execute(
        update(admin_accounts)
        .where(admin_accounts.c.id == admin["id"])
        .values(last_login_at=datetime.utcnow())
    )
    result = await conn.execute(select(admin_accounts).where(admin_accounts.c.id == admin["id"]))
    admin_refetched = result.mappings().first()
    if not admin_refetched:
        raise HTTPException(status_code=401, detail="证明凭据无效")
    token = create_access_token(subject=str(admin_refetched["id"]))
    return {
        "access_token": token,
        "token_type": "bearer",
        "account": jsonable_encoder(await public_admin(dict(admin_refetched), conn)),
    }
@router.post("/user/register")
async def register_user(payload: UserRegisterRequest, conn: AsyncConnection = Depends(get_db)) -> dict:
    existing = await conn.execute(select(users.c.id).where(users.c.phone == payload.phone))
    if existing.first():
        raise HTTPException(status_code=409, detail="手机号已注册，请直接登录")
    now = datetime.utcnow()
    res = await conn.execute(
        insert(users).values(
            name=payload.name,
            phone=payload.phone,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            is_active=True,
            created_at=now,
            updated_at=now,
        )
    )
    user_id = res.lastrowid
    result = await conn.execute(select(users).where(users.c.id == user_id))
    user = result.mappings().first()
    if not user:
        raise HTTPException(status_code=500, detail="注册失败或未找到新用户")
    token = create_access_token(subject=str(user_id), extra={"typ": "user"})
    return {"ok": True, "data": {"token": token, "user": jsonable_encoder(public_user(dict(user)))}}
@router.post("/user/login")
async def login_user(payload: UserLoginRequest, conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(select(users).where(users.c.phone == payload.phone))
    user = result.mappings().first()
    if not user or not user["is_active"]:
        raise HTTPException(status_code=401, detail="手机号或密码错误")
    if not user.get("hashed_password"):
        raise HTTPException(status_code=401, detail="手机号或密码错误")
    if not verify_password(payload.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="手机号或密码错误")
    await conn.execute(
        update(users).where(users.c.id == user["id"]).values(updated_at=datetime.utcnow())
    )
    result = await conn.execute(select(users).where(users.c.id == user["id"]))
    user_refetched = result.mappings().first()
    if not user_refetched:
        raise HTTPException(status_code=401, detail="手机号或密码错误")
    token = create_access_token(subject=str(user_refetched["id"]), extra={"typ": "user"})
    return {"ok": True, "data": {"token": token, "user": jsonable_encoder(public_user(dict(user_refetched)))}}
@router.get("/me")
async def me(admin: dict = Depends(get_current_admin), conn: AsyncConnection = Depends(get_db)) -> dict:
    return {"ok": True, "data": jsonable_encoder(await public_admin(dict(admin), conn))}
@router.get("/user/me")
async def me_user(user: dict = Depends(get_current_user)) -> dict:
    return {"ok": True, "data": jsonable_encoder(public_user(dict(user)))}
