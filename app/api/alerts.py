from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy import desc, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.core.rbac import require_permissions
from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import cold_chain_alerts
router = APIRouter(prefix="/alerts", tags=["告警中心"])
def alert_to_dict(alert: dict) -> dict:
    return {
        "id": alert["id"],
        "order_id": alert["order_id"],
        "message": alert["message"],
        "temperature_c": alert["temperature_c"],
        "min_temp": alert["min_temp"],
        "max_temp": alert["max_temp"],
        "acknowledged": alert.get("resolved_at") is not None,
        "created_at": alert["created_at"],
    }
@router.get("")
async def list_alerts(
    acknowledged: bool | None = None,
    limit: int = 50,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["alert:read"])),
) -> dict:
    query = select(cold_chain_alerts)
    if acknowledged is True:
        query = query.where(cold_chain_alerts.c.resolved_at.is_not(None))
    if acknowledged is False:
        query = query.where(cold_chain_alerts.c.resolved_at.is_(None))
    result = await conn.execute(query.order_by(desc(cold_chain_alerts.c.created_at)).offset(offset).limit(limit))
    items = result.mappings().all()
    return {"ok": True, "data": jsonable_encoder([alert_to_dict(dict(a)) for a in items])}
@router.post("/{alert_id}/ack")
async def acknowledge(
    alert_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["alert:read"])),
) -> dict:
    result = await conn.execute(select(cold_chain_alerts).where(cold_chain_alerts.c.id == alert_id))
    alert = result.mappings().first()
    if not alert:
        raise HTTPException(status_code=404, detail="告警信息不存在")
    if alert.get("resolved_at") is None:
        await conn.execute(
            update(cold_chain_alerts)
            .where(cold_chain_alerts.c.id == alert_id)
            .values(resolved_at=datetime.utcnow())
        )
        result = await conn.execute(select(cold_chain_alerts).where(cold_chain_alerts.c.id == alert_id))
        alert = result.mappings().first()
        if not alert:
            raise HTTPException(status_code=404, detail="无法读取已确认的告警记录")
    return {"ok": True, "data": jsonable_encoder(alert_to_dict(dict(alert)))}
