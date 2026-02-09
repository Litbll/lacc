from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_user
from app.db.session import get_db
from app.db.tables import memberships, orders

router = APIRouter(prefix="/memberships")

TIERS = [
    ("platinum", 10000),
    ("gold", 5000),
    ("silver", 2000),
    ("bronze", 0),
]


def calc_tier(spend: float) -> str:
    for tier, requirement in TIERS:
        if spend >= requirement:
            return tier
    return "bronze"


@router.get("/{user_id:int}")
async def get_membership(user_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(
        select(func.sum(orders.c.total_price)).where(
            orders.c.user_id == user_id, orders.c.status == "delivered"
        )
    )
    spend = result.scalar() or 0.0
    tier = calc_tier(spend)

    result = await conn.execute(select(memberships).where(memberships.c.user_id == user_id).limit(1))
    membership = result.mappings().first()
    if membership:
        await conn.execute(
            update(memberships)
            .where(memberships.c.id == membership["id"])
            .values(tier=tier, annual_spend=spend)
        )
    else:
        res = await conn.execute(
            insert(memberships).values(user_id=user_id, tier=tier, points=0, annual_spend=spend)
        )
        membership = {"id": res.lastrowid, "user_id": user_id, "tier": tier, "points": 0, "annual_spend": spend}

    result = await conn.execute(select(memberships).where(memberships.c.user_id == user_id).limit(1))
    membership = result.mappings().first()
    return {"ok": True, "data": jsonable_encoder(membership)}


@router.get("/me")
async def get_my_membership(
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    return await get_membership(int(user["id"]), conn)
