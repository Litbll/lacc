from __future__ import annotations

from typing import Iterable

from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import admin_account_roles, permissions, role_permissions, roles


async def get_admin_role_codes(admin_id: int, conn: AsyncConnection) -> list[str]:
    try:
        result = await conn.execute(
            select(roles.c.code)
            .select_from(admin_account_roles.join(roles, roles.c.id == admin_account_roles.c.role_id))
            .where(admin_account_roles.c.admin_account_id == admin_id)
        )
        return [r[0] for r in result.all()]
    except Exception:
        return []


async def get_admin_permissions(admin_id: int, conn: AsyncConnection) -> list[str]:
    try:
        result = await conn.execute(
            select(permissions.c.code)
            .select_from(
                admin_account_roles.join(roles, roles.c.id == admin_account_roles.c.role_id)
                .join(role_permissions, role_permissions.c.role_id == roles.c.id)
                .join(permissions, permissions.c.id == role_permissions.c.permission_id)
            )
            .where(admin_account_roles.c.admin_account_id == admin_id)
            .distinct()
        )
        return [r[0] for r in result.all()]
    except Exception:
        return []


async def get_admin_data_scope(admin_id: int, conn: AsyncConnection) -> str:
    try:
        result = await conn.execute(
            select(roles.c.data_scope)
            .select_from(admin_account_roles.join(roles, roles.c.id == admin_account_roles.c.role_id))
            .where(admin_account_roles.c.admin_account_id == admin_id)
        )
        scopes = {str(r[0]) for r in result.all() if r[0]}
    except Exception:
        scopes = set()

    if "all" in scopes:
        return "all"
    if "department" in scopes:
        return "department"
    if "self" in scopes:
        return "self"
    return "all"


async def get_current_admin_ctx(
    admin: dict = Depends(get_current_admin),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    admin_id = int(admin["id"])
    role_codes = await get_admin_role_codes(admin_id, conn)
    perm_codes = await get_admin_permissions(admin_id, conn)
    data_scope = await get_admin_data_scope(admin_id, conn)

    # Backward compatible super admin: if old schema only has `role=admin`, allow everything.
    # This avoids locking you out when RBAC tables are not initialized yet.
    if not role_codes and not perm_codes and admin.get("role") == "admin":
        role_codes = ["super_admin"]
        perm_codes = ["*"]

    return {
        "account": admin,
        "role_codes": role_codes,
        "permissions": perm_codes,
        "data_scope": data_scope,
    }


def require_permissions(required: Iterable[str]):
    required_set = set(required)

    async def _dep(ctx: dict = Depends(get_current_admin_ctx)) -> dict:
        perms: set[str] = set(ctx.get("permissions") or [])
        if "*" in perms:
            return ctx
        if not required_set.issubset(perms):
            raise HTTPException(status_code=403, detail="权限不足")
        return ctx

    return _dep
