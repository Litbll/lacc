from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import cold_chain_alerts, drones, orders

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/metrics")
async def metrics(conn: AsyncConnection = Depends(get_db), _admin=Depends(get_current_admin)) -> dict:
    drones_total = (await conn.execute(select(func.count(drones.c.id)))).scalar() or 0
    drones_in_flight = (
        await conn.execute(select(func.count(drones.c.id)).where(drones.c.status == "in_flight"))
    ).scalar() or 0

    orders_total = (await conn.execute(select(func.count(orders.c.id)))).scalar() or 0
    result = await conn.execute(select(orders.c.status, func.count(orders.c.id)).group_by(orders.c.status))
    orders_by_status = {status: count for status, count in result.all()}

    alerts_unack = (
        await conn.execute(
            select(func.count(cold_chain_alerts.c.id)).where(cold_chain_alerts.c.resolved_at.is_(None))
        )
    ).scalar() or 0

    data = {
        "drones_total": int(drones_total),
        "drones_in_flight": int(drones_in_flight),
        "orders_total": int(orders_total),
        "orders_by_status": {str(k): int(v) for k, v in orders_by_status.items()},
        "alerts_unacknowledged": int(alerts_unack),
    }
    return {"ok": True, "data": jsonable_encoder(data)}
