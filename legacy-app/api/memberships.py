import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.rbac import require_permissions
from app.core.security import get_current_admin, get_current_user
from app.db.session import get_db
from app.db.tables import (
    membership_ledger,
    membership_tiers,
    memberships,
    orders,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/memberships")
router_admin = APIRouter(prefix="/admin/memberships", tags=["会员管理"])


class TierCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=32)
    name: str = Field(..., min_length=1, max_length=64)
    level: int = Field(..., ge=1)
    quarter_spend_threshold: float = Field(..., ge=0)


class TierUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=64)
    level: int | None = Field(None, ge=1)
    quarter_spend_threshold: float | None = Field(None, ge=0)


def quarter_start(dt: datetime) -> datetime:
    month = ((dt.month - 1) // 3) * 3 + 1
    return datetime(dt.year, month, 1)


async def get_membership_data(conn: AsyncConnection, user_id: int) -> dict | None:
    try:
        now = datetime.utcnow()
        q_start = quarter_start(now)

        quarter_spend = float(
            (
                await conn.execute(
                    select(func.sum(orders.c.total_price)).where(
                        orders.c.user_id == user_id,
                        orders.c.status == "delivered",
                        orders.c.updated_at >= q_start,
                    )
                )
            ).scalar()
            or 0.0
        )

        points = int(
            (
                await conn.execute(
                    select(func.sum(membership_ledger.c.points_change)).where(membership_ledger.c.user_id == user_id)
                )
            ).scalar()
            or 0
        )

        tiers_result = await conn.execute(
            select(membership_tiers).order_by(membership_tiers.c.quarter_spend_threshold.asc())
        )
        tiers = tiers_result.mappings().all()
        tier_code = tiers[0]["code"] if tiers else "tier_1"
        for t in tiers:
            if quarter_spend >= float(t["quarter_spend_threshold"]):
                tier_code = t["code"]
        tier_info = next((t for t in tiers if t["code"] == tier_code), None)

        existing = (await conn.execute(select(memberships).where(memberships.c.user_id == user_id))).mappings().first()
        membership_record = {}

        if existing:
            await conn.execute(
                update(memberships)
                .where(memberships.c.user_id == user_id)
                .values(
                    tier=tier_code,
                    points=points,
                    annual_spend=quarter_spend,
                    updated_at=datetime.utcnow(),
                )
            )
            membership_record = dict(existing)
            membership_record.update({"tier": tier_code, "points": points, "annual_spend": quarter_spend})
        else:
            res = await conn.execute(
                insert(memberships).values(
                    user_id=user_id,
                    tier=tier_code,
                    points=points,
                    annual_spend=quarter_spend,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                )
            )
            inserted_id = res.lastrowid
            if not inserted_id:
                inserted_id = (
                    await conn.execute(select(memberships.c.id).where(memberships.c.user_id == user_id))
                ).scalar()

            membership_record = {
                "id": inserted_id,
                "user_id": user_id,
                "tier": tier_code,
                "points": points,
                "annual_spend": quarter_spend,
            }

        payload = dict(membership_record)
        payload["tier_name"] = tier_info["name"] if tier_info else None
        payload["tier_level"] = int(tier_info["level"]) if tier_info else None
        payload["quarter_spend"] = quarter_spend
        payload["quarter_threshold"] = float(tier_info["quarter_spend_threshold"]) if tier_info else None
        return payload
    except Exception as e:
        logger.exception(f"Error in get_membership_data for user {user_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal error calculating membership")


@router.get("/tiers")
async def list_membership_tiers(conn: AsyncConnection = Depends(get_db)) -> dict:
    rows = (await conn.execute(select(membership_tiers).order_by(membership_tiers.c.level.asc()))).mappings().all()
    return {"ok": True, "data": jsonable_encoder(rows)}


@router.get("/{user_id:int}")
async def get_membership(user_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    data = await get_membership_data(conn, user_id)
    return {"ok": True, "data": jsonable_encoder(data)}


@router.get("/me")
async def get_my_membership(
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    data = await get_membership_data(conn, int(user["id"]))
    return {"ok": True, "data": jsonable_encoder(data)}


@router_admin.get("/tiers")
async def admin_list_tiers(
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    rows = (
        await conn.execute(select(membership_tiers).order_by(membership_tiers.c.level.asc()))
    ).mappings().all()
    return {"ok": True, "data": jsonable_encoder(rows)}


@router_admin.post("/tiers")
async def admin_create_tier(
    payload: TierCreate,
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    try:
        res = await conn.execute(
            insert(membership_tiers).values(
                code=payload.code,
                name=payload.name,
                level=payload.level,
                quarter_spend_threshold=payload.quarter_spend_threshold,
                created_at=now,
                updated_at=now,
            )
        )
    except Exception:
        raise HTTPException(status_code=400, detail="会员等级创建失败（code 可能重复）")
    row = (
        await conn.execute(select(membership_tiers).where(membership_tiers.c.id == res.lastrowid))
    ).mappings().first()
    return {"ok": True, "data": jsonable_encoder(row)}


@router_admin.patch("/tiers/{tier_id}")
async def admin_update_tier(
    tier_id: int,
    payload: TierUpdate,
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    values = payload.model_dump(exclude_none=True)
    if not values:
        return {"ok": True, "data": None}
    values["updated_at"] = datetime.utcnow()
    await conn.execute(update(membership_tiers).where(membership_tiers.c.id == tier_id).values(**values))
    row = (
        await conn.execute(select(membership_tiers).where(membership_tiers.c.id == tier_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="会员等级不存在")
    return {"ok": True, "data": jsonable_encoder(row)}


@router_admin.delete("/tiers/{tier_id}")
async def admin_delete_tier(
    tier_id: int,
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(select(membership_tiers).where(membership_tiers.c.id == tier_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="会员等级不存在")
    await conn.execute(delete(membership_tiers).where(membership_tiers.c.id == tier_id))
    return {"ok": True, "data": {"id": tier_id}}
