from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import func, insert, select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_user
from app.db.session import get_db
from app.db.tables import coupon_issues, memberships, orders, users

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


@router.get("/me/summary")
async def get_my_summary(
    current_user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    membership_result = await conn.execute(
        select(memberships.c.points).where(memberships.c.user_id == current_user["id"]).limit(1)
    )
    membership = membership_result.mappings().first()
    points = int(membership["points"]) if membership else 0

    counts: dict[str, int] = {}
    counts_result = await conn.execute(
        select(orders.c.status, func.count().label("cnt"))
        .where(orders.c.user_id == current_user["id"])
        .group_by(orders.c.status)
    )
    for row in counts_result.mappings().all():
        counts[str(row["status"])] = int(row["cnt"])

    coupon_count = int(
        (
            await conn.execute(
                select(func.count(coupon_issues.c.id)).where(
                    coupon_issues.c.user_id == current_user["id"],
                    coupon_issues.c.status == "unused",
                )
            )
        ).scalar()
        or 0
    )

    summary = {
        "balance": 0.0,
        "coupons": coupon_count,
        "points": points,
        "order_counts": counts,
        "total_orders": sum(counts.values()),
    }
    return {"ok": True, "data": jsonable_encoder(summary)}
