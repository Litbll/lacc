from datetime import datetime

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_user
from app.db.session import get_db
from app.db.tables import membership_ledger, membership_tiers, memberships, orders

router = APIRouter(prefix="/memberships")

def quarter_start(dt: datetime) -> datetime:
    month = ((dt.month - 1) // 3) * 3 + 1
    return datetime(dt.year, month, 1)


@router.get("/{user_id:int}")
async def get_membership(user_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    now = datetime.utcnow()
    q_start = quarter_start(now)

    result = await conn.execute(
        select(func.sum(orders.c.total_price)).where(
            orders.c.user_id == user_id, orders.c.status == "delivered", orders.c.updated_at >= q_start
        )
    )
    spend = float(result.scalar() or 0.0)

    tiers_result = await conn.execute(
        select(membership_tiers).order_by(membership_tiers.c.quarter_spend_threshold.asc())
    )
    tiers = tiers_result.mappings().all()
    tier_code = tiers[0]["code"] if tiers else "tier_1"
    for t in tiers:
        if spend >= float(t["quarter_spend_threshold"]):
            tier_code = t["code"]
    tier_info = next((t for t in tiers if t["code"] == tier_code), None)

    points = int(
        (
            await conn.execute(
                select(func.sum(membership_ledger.c.points_change)).where(membership_ledger.c.user_id == user_id)
            )
        ).scalar()
        or 0
    )

    result = await conn.execute(select(memberships).where(memberships.c.user_id == user_id).limit(1))
    membership = result.mappings().first()
    if membership:
        await conn.execute(
            update(memberships)
            .where(memberships.c.id == membership["id"])
            .values(tier=tier_code, points=points, annual_spend=spend, updated_at=datetime.utcnow())
        )
    else:
        res = await conn.execute(
            insert(memberships).values(
                user_id=user_id,
                tier=tier_code,
                points=points,
                annual_spend=spend,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
        )
        membership = {
            "id": res.lastrowid,
            "user_id": user_id,
            "tier": tier_code,
            "points": points,
            "annual_spend": spend,
        }

    result = await conn.execute(select(memberships).where(memberships.c.user_id == user_id).limit(1))
    membership = result.mappings().first()
    if not membership:
        return {"ok": True, "data": None}
    payload = dict(membership)
    payload["tier_name"] = tier_info["name"] if tier_info else None
    payload["tier_level"] = int(tier_info["level"]) if tier_info else None
    payload["quarter_spend"] = spend
    payload["quarter_threshold"] = float(tier_info["quarter_spend_threshold"]) if tier_info else None
    return {"ok": True, "data": jsonable_encoder(payload)}


@router.get("/me")
async def get_my_membership(
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    return await get_membership(int(user["id"]), conn)
