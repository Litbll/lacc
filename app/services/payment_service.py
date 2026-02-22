from __future__ import annotations
from datetime import datetime
from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.tables import orders, payments
def _now() -> datetime:
    return datetime.utcnow()
async def get_payment_by_order(conn: AsyncConnection, order_id: int) -> dict | None:
    result = await conn.execute(select(payments).where(payments.c.order_id == order_id).limit(1))
    row = result.mappings().first()
    return dict(row) if row else None
async def create_payment(
    conn: AsyncConnection,
    *,
    order_id: int,
    amount: float,
    method: str,
    idempotency_key: str | None = None,
) -> dict:
    if idempotency_key:
        result = await conn.execute(
            select(payments).where(payments.c.idempotency_key == idempotency_key).limit(1)
        )
        existing = result.mappings().first()
        if existing:
            return dict(existing)
    existing_payment = await get_payment_by_order(conn, order_id)
    if existing_payment:
        return existing_payment
    payload = {
        "order_id": order_id,
        "amount": float(amount),
        "method": method,
        "status": "pending",
        "idempotency_key": idempotency_key,
        "created_at": _now(),
        "updated_at": _now(),
    }
    res = await conn.execute(insert(payments).values(**payload))
    payload["id"] = res.lastrowid
    return payload
async def confirm_payment(conn: AsyncConnection, payment_id: int) -> dict:
    result = await conn.execute(select(payments).where(payments.c.id == payment_id).limit(1))
    payment = result.mappings().first()
    if not payment:
        raise ValueError("payment_not_found")
    if payment["status"] != "paid":
        await conn.execute(
            update(payments)
            .where(payments.c.id == payment_id)
            .values(status="paid", updated_at=_now())
        )
        await conn.execute(
            update(orders)
            .where(orders.c.id == payment["order_id"])
            .where(orders.c.status.in_(["created", "pending"]))
            .values(status="paid", updated_at=_now())
        )
        result = await conn.execute(select(payments).where(payments.c.id == payment_id).limit(1))
        payment = result.mappings().first()
        if not payment:
             raise ValueError("payment_not_found")
    return dict(payment)
async def refund_payment(conn: AsyncConnection, payment_id: int) -> dict:
    result = await conn.execute(select(payments).where(payments.c.id == payment_id).limit(1))
    payment = result.mappings().first()
    if not payment:
        raise ValueError("payment_not_found")
    if payment["status"] != "refunded":
        await conn.execute(
            update(payments)
            .where(payments.c.id == payment_id)
            .values(status="refunded", updated_at=_now())
        )
        result = await conn.execute(select(payments).where(payments.c.id == payment_id).limit(1))
        payment = result.mappings().first()
        if not payment:
             raise ValueError("payment_not_found")
    return dict(payment)
