from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import orders
from app.schemas.payment import PaymentInitiateRequest
from app.services.payment_service import confirm_payment, create_payment, get_payment_by_order, refund_payment

router = APIRouter(prefix="/payments", tags=["payments"])


@router.get("/order/{order_id}")
async def get_payment(order_id: int, conn: AsyncConnection = Depends(get_db), _admin=Depends(get_current_admin)) -> dict:
    payment = await get_payment_by_order(conn, order_id)
    return {"ok": True, "data": jsonable_encoder(payment)}


@router.post("/initiate")
async def initiate_payment(
    payload: PaymentInitiateRequest,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    result = await conn.execute(select(orders).where(orders.c.id == payload.order_id).limit(1))
    order = result.mappings().first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if payload.method != order["payment_method"]:
        raise HTTPException(status_code=409, detail="Payment method mismatch")

    payment = await create_payment(
        conn,
        order_id=payload.order_id,
        amount=float(order["total_price"]),
        method=payload.method,
        idempotency_key=payload.idempotency_key,
    )
    return {"ok": True, "data": jsonable_encoder(payment)}


@router.post("/{payment_id}/confirm")
async def confirm_payment_endpoint(
    payment_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    try:
        payment = await confirm_payment(conn, payment_id)
    except ValueError as err:
        if str(err) == "payment_not_found":
            raise HTTPException(status_code=404, detail="Payment not found")
        raise
    return {"ok": True, "data": jsonable_encoder(payment)}


@router.post("/{payment_id}/refund")
async def refund_payment_endpoint(
    payment_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    try:
        payment = await refund_payment(conn, payment_id)
    except ValueError as err:
        if str(err) == "payment_not_found":
            raise HTTPException(status_code=404, detail="Payment not found")
        raise
    return {"ok": True, "data": jsonable_encoder(payment)}
