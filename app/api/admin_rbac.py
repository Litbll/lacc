from __future__ import annotations
from typing import Any
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.core.rbac import get_current_admin_ctx, require_permissions
from app.core.security import get_current_admin, hash_password, verify_password
from app.db.session import get_db
from app.db.tables import (
    admin_account_roles,
    admin_accounts,
    departments,
    permissions,
    role_permissions,
    roles,
    users,
)
router = APIRouter(prefix="/admin", tags=["组织与权限"])
class DepartmentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=64)
    parent_id: int | None = None
class RoleCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=64)
    description: str | None = Field(None, max_length=255)
    data_scope: str = Field("all", max_length=32)
class RoleUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=64)
    description: str | None = Field(None, max_length=255)
    data_scope: str | None = Field(None, max_length=32)
class RolePermissionsUpdate(BaseModel):
    permission_codes: list[str] = Field(default_factory=list)
class EmployeeCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    display_name: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=6, max_length=64)
    department_id: int | None = None
    supervisor_id: int | None = None
    role_ids: list[int] = Field(default_factory=list)
    is_active: bool = True
class EmployeeUpdate(BaseModel):
    display_name: str | None = Field(None, min_length=1, max_length=64)
    department_id: int | None = None
    supervisor_id: int | None = None
    role_ids: list[int] | None = None
    is_active: bool | None = None
class ResetPassword(BaseModel):
    password: str = Field(..., min_length=6, max_length=64)
class SelfUpdate(BaseModel):
    display_name: str | None = Field(None, min_length=1, max_length=64)
class SelfPasswordUpdate(BaseModel):
    current_password: str = Field(..., min_length=6, max_length=64)
    new_password: str = Field(..., min_length=6, max_length=64)
@router.get("/departments")
async def list_departments(
    _ctx=Depends(require_permissions(["system:rbac:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    result = await conn.execute(select(departments).order_by(departments.c.id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}
@router.post("/departments")
async def create_department(
    payload: DepartmentCreate,
    _ctx=Depends(require_permissions(["system:rbac:write"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    try:
        res = await conn.execute(
            insert(departments).values(
                name=payload.name,
                parent_id=payload.parent_id,
                created_at=now,
                updated_at=now,
            )
        )
    except Exception:
        raise HTTPException(status_code=400, detail="部门创建失败（名称可能重复）")
    dep_id = int(res.lastrowid)
    result = await conn.execute(select(departments).where(departments.c.id == dep_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}
@router.get("/permissions")
async def list_permissions(
    _ctx=Depends(require_permissions(["system:rbac:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    result = await conn.execute(select(permissions).order_by(permissions.c.code))
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}
@router.get("/roles")
async def list_roles(
    _ctx=Depends(require_permissions(["system:rbac:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    roles_result = await conn.execute(select(roles).order_by(roles.c.id))
    role_rows = roles_result.mappings().all()
    if not role_rows:
        return {"ok": True, "data": []}
    rp_result = await conn.execute(
        select(role_permissions.c.role_id, permissions.c.code)
        .select_from(role_permissions.join(permissions, permissions.c.id == role_permissions.c.permission_id))
        .order_by(role_permissions.c.role_id)
    )
    rp_map: dict[int, list[str]] = {}
    for row in rp_result.all():
        rp_map.setdefault(int(row[0]), []).append(str(row[1]))
    data = []
    for r in role_rows:
        item = dict(r)
        item["permission_codes"] = rp_map.get(int(r["id"]), [])
        data.append(item)
    return {"ok": True, "data": jsonable_encoder(data)}
@router.post("/roles")
async def create_role(
    payload: RoleCreate,
    _ctx=Depends(require_permissions(["system:rbac:write"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    try:
        res = await conn.execute(
            insert(roles).values(
                code=payload.code,
                name=payload.name,
                description=payload.description,
                data_scope=payload.data_scope or "all",
                is_system=False,
                created_at=now,
                updated_at=now,
            )
        )
    except Exception:
        raise HTTPException(status_code=400, detail="角色创建失败（code 可能重复）")
    role_id = int(res.lastrowid)
    result = await conn.execute(select(roles).where(roles.c.id == role_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}
@router.put("/roles/{role_id}")
async def update_role(
    role_id: int,
    payload: RoleUpdate,
    _ctx=Depends(require_permissions(["system:rbac:write"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    values: dict = {}
    if payload.name is not None:
        values["name"] = payload.name
    if payload.description is not None:
        values["description"] = payload.description
    if payload.data_scope is not None:
        values["data_scope"] = payload.data_scope
    if not values:
        return {"ok": True, "data": None}
    values["updated_at"] = datetime.utcnow()
    await conn.execute(update(roles).where(roles.c.id == role_id).values(**values))
    result = await conn.execute(select(roles).where(roles.c.id == role_id))
    row = result.mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="角色不存在")
    return {"ok": True, "data": jsonable_encoder(row)}
@router.delete("/roles/{role_id}")
async def delete_role(
    role_id: int,
    _ctx=Depends(require_permissions(["system:rbac:write"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (await conn.execute(select(roles).where(roles.c.id == role_id))).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="角色不存在")
    if row.get("is_system"):
        raise HTTPException(status_code=403, detail="系统角色不可删除")
    await conn.execute(delete(roles).where(roles.c.id == role_id))
    return {"ok": True, "data": {"deleted": True}}
@router.put("/roles/{role_id}/permissions")
async def replace_role_permissions(
    role_id: int,
    payload: RolePermissionsUpdate,
    _ctx=Depends(require_permissions(["system:rbac:write"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    role_row = (await conn.execute(select(roles).where(roles.c.id == role_id))).mappings().first()
    if not role_row:
        raise HTTPException(status_code=404, detail="角色不存在")
    codes = [c.strip() for c in payload.permission_codes if c and c.strip()]
    if codes:
        perms = (
            await conn.execute(
                select(permissions.c.id, permissions.c.code).where(permissions.c.code.in_(codes))
            )
        ).all()
        found_codes = {str(p[1]) for p in perms}
        missing = [c for c in codes if c not in found_codes]
        if missing:
            raise HTTPException(status_code=400, detail=f"权限不存在：{', '.join(missing)}")
        perm_ids = [int(p[0]) for p in perms]
    else:
        perm_ids = []
    await conn.execute(delete(role_permissions).where(role_permissions.c.role_id == role_id))
    if perm_ids:
        await conn.execute(
            insert(role_permissions),
            [{"role_id": role_id, "permission_id": pid} for pid in perm_ids],
        )
    return {"ok": True, "data": {"role_id": role_id, "permission_codes": codes}}
async def _employee_out(conn: AsyncConnection, admin_row: dict) -> dict:
    admin_id = int(admin_row["id"])
    roles_result = await conn.execute(
        select(roles.c.id, roles.c.code, roles.c.name)
        .select_from(admin_account_roles.join(roles, roles.c.id == admin_account_roles.c.role_id))
        .where(admin_account_roles.c.admin_account_id == admin_id)
        .order_by(roles.c.id)
    )
    role_list = [{"id": int(r[0]), "code": str(r[1]), "name": str(r[2])} for r in roles_result.all()]
    dep = None
    if admin_row.get("department_id"):
        dep_row = (
            await conn.execute(select(departments).where(departments.c.id == admin_row["department_id"]))
        ).mappings().first()
        if dep_row:
            dep = {"id": int(dep_row["id"]), "name": str(dep_row["name"])}
    data = dict(admin_row)
    data["roles"] = role_list
    data["department"] = dep
    return data
@router.get("/employees")
async def list_employees(
    _ctx=Depends(require_permissions(["system:employee:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    scope = str(_ctx.get("data_scope") or "all")
    query = select(admin_accounts).order_by(admin_accounts.c.id)
    if scope == "self":
        query = query.where(admin_accounts.c.id == int(_ctx["account"]["id"]))
    elif scope == "department":
        dept_id = _ctx["account"].get("department_id")
        if dept_id:
            query = query.where(admin_accounts.c.department_id == int(dept_id))
        else:
            query = query.where(admin_accounts.c.id == int(_ctx["account"]["id"]))
    result = await conn.execute(query)
    rows = result.mappings().all()
    data = [await _employee_out(conn, dict(r)) for r in rows]
    return {"ok": True, "data": jsonable_encoder(data)}
@router.post("/employees")
async def create_employee(
    payload: EmployeeCreate,
    _ctx=Depends(require_permissions(["system:employee:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    try:
        res = await conn.execute(
            insert(admin_accounts).values(
                username=payload.username,
                display_name=payload.display_name,
                role="employee",
                department_id=payload.department_id,
                supervisor_id=payload.supervisor_id,
                hashed_password=hash_password(payload.password),
                is_active=payload.is_active,
                last_login_at=None,
                created_at=now,
                updated_at=now,
            )
        )
    except Exception:
        raise HTTPException(status_code=400, detail="员工创建失败（用户名可能重复）")
    admin_id = int(res.lastrowid)
    if payload.role_ids:
        await conn.execute(
            insert(admin_account_roles),
            [{"admin_account_id": admin_id, "role_id": rid} for rid in payload.role_ids],
        )
    row = (await conn.execute(select(admin_accounts).where(admin_accounts.c.id == admin_id))).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="员工创建成功但无法读取")
    return {"ok": True, "data": jsonable_encoder(await _employee_out(conn, dict(row)))}
@router.patch("/employees/{admin_id}")
async def update_employee(
    admin_id: int,
    payload: EmployeeUpdate,
    _ctx=Depends(require_permissions(["system:employee:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (await conn.execute(select(admin_accounts).where(admin_accounts.c.id == admin_id))).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="员工不存在")
    values: dict[str, Any] = {"updated_at": datetime.utcnow()}
    if payload.display_name is not None:
        values["display_name"] = payload.display_name
    if payload.department_id is not None:
        values["department_id"] = payload.department_id
    if payload.supervisor_id is not None:
        values["supervisor_id"] = payload.supervisor_id
    if payload.is_active is not None:
        values["is_active"] = payload.is_active
    await conn.execute(update(admin_accounts).where(admin_accounts.c.id == admin_id).values(**values))
    if payload.role_ids is not None:
        await conn.execute(delete(admin_account_roles).where(admin_account_roles.c.admin_account_id == admin_id))
        if payload.role_ids:
            await conn.execute(
                insert(admin_account_roles),
                [{"admin_account_id": admin_id, "role_id": rid} for rid in payload.role_ids],
            )
    row2 = (await conn.execute(select(admin_accounts).where(admin_accounts.c.id == admin_id))).mappings().first()
    if not row2:
        raise HTTPException(status_code=404, detail="更新员工信息成功但获取最新数据失败")
    return {"ok": True, "data": jsonable_encoder(await _employee_out(conn, dict(row2)))}
@router.post("/employees/{admin_id}/reset-password")
async def reset_employee_password(
    admin_id: int,
    payload: ResetPassword,
    _ctx=Depends(require_permissions(["system:employee:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (await conn.execute(select(admin_accounts).where(admin_accounts.c.id == admin_id))).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="员工不存在")
    await conn.execute(
        update(admin_accounts)
        .where(admin_accounts.c.id == admin_id)
        .values(hashed_password=hash_password(payload.password), updated_at=datetime.utcnow())
    )
    return {"ok": True, "data": {"id": admin_id}}
@router.get("/consumers")
async def list_consumers(
    _ctx=Depends(require_permissions(["system:consumer:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    result = await conn.execute(select(users).order_by(users.c.id.desc()).limit(500))
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}
@router.patch("/consumers/{user_id}")
async def update_consumer(
    user_id: int,
    payload: dict,
    _ctx=Depends(require_permissions(["system:consumer:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (await conn.execute(select(users).where(users.c.id == user_id))).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="消费者不存在")
    is_active = payload.get("is_active")
    if is_active is None:
        raise HTTPException(status_code=400, detail="缺少字段：is_active")
    await conn.execute(
        update(users).where(users.c.id == user_id).values(is_active=bool(is_active), updated_at=datetime.utcnow())
    )
    row2 = (await conn.execute(select(users).where(users.c.id == user_id))).mappings().first()
    return {"ok": True, "data": jsonable_encoder(row2)}
@router.post("/consumers/{user_id}/reset-password")
async def reset_consumer_password(
    user_id: int,
    payload: ResetPassword,
    _ctx=Depends(require_permissions(["system:consumer:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (await conn.execute(select(users).where(users.c.id == user_id))).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="消费者不存在")
    await conn.execute(
        update(users)
        .where(users.c.id == user_id)
        .values(hashed_password=hash_password(payload.password), updated_at=datetime.utcnow())
    )
    return {"ok": True, "data": {"id": user_id}}
@router.get("/me")
async def admin_me(ctx: dict = Depends(get_current_admin_ctx)) -> dict:
    safe = dict(ctx)
    account = dict(safe.get("account") or {})
    account.pop("hashed_password", None)
    safe["account"] = account
    return {"ok": True, "data": jsonable_encoder(safe)}
@router.patch("/me")
async def update_me(
    payload: SelfUpdate,
    admin: dict = Depends(get_current_admin),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    values: dict = {}
    if payload.display_name is not None:
        values["display_name"] = payload.display_name
    if not values:
        return {"ok": True, "data": None}
    values["updated_at"] = datetime.utcnow()
    await conn.execute(update(admin_accounts).where(admin_accounts.c.id == admin["id"]).values(**values))
    row = (await conn.execute(select(admin_accounts).where(admin_accounts.c.id == admin["id"]))).mappings().first()
    if row and "hashed_password" in row:
        row_dict = dict(row)
        row_dict.pop("hashed_password", None)
        return {"ok": True, "data": jsonable_encoder(row_dict)}
    return {"ok": True, "data": jsonable_encoder(row)}
@router.post("/me/password")
async def update_me_password(
    payload: SelfPasswordUpdate,
    admin: dict = Depends(get_current_admin),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    if not verify_password(payload.current_password, admin.get("hashed_password") or ""):
        raise HTTPException(status_code=400, detail="当前密码不正确")
    await conn.execute(
        update(admin_accounts)
        .where(admin_accounts.c.id == admin["id"])
        .values(hashed_password=hash_password(payload.new_password), updated_at=datetime.utcnow())
    )
    return {"ok": True, "data": {"id": admin["id"]}}
