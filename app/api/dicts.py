import json
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import app_dicts

public_router = APIRouter(prefix="/dicts", tags=["公共字典"])
admin_router = APIRouter(prefix="/admin", tags=["管理字典"])


def _dict_payload() -> dict:
    order_status = [
        {"value": "created", "label": "已创建", "tag": "info"},
        {"value": "paid", "label": "已支付", "tag": "success"},
        {"value": "dispatched", "label": "已派单", "tag": "warning"},
        {"value": "in_transit", "label": "配送中", "tag": "warning"},
        {"value": "delivered", "label": "已送达", "tag": "success"},
        {"value": "cancelled", "label": "已取消", "tag": "danger"},
    ]
    return {
        "common_all": {"value": "", "label": "全部"},
        "order_status": order_status,
        "order_status_filters": [{"value": "", "label": "全部"}, *order_status],
        "drone_status": [
            {"value": "idle", "label": "待命", "tag": "info"},
            {"value": "in_flight", "label": "在飞", "tag": "success"},
            {"value": "maintenance", "label": "维护中", "tag": "warning"},
            {"value": "offline", "label": "离线", "tag": "danger"},
        ],
        "delivery_point_status": [
            {"value": "active", "label": "启用", "tag": "success"},
            {"value": "inactive", "label": "停用", "tag": "info"},
        ],
        "cold_chain_type": [
            {"value": "normal", "label": "常温"},
            {"value": "cold", "label": "冷藏"},
            {"value": "frozen", "label": "冷冻"},
        ],
        "product_sort": [
            {"value": "", "label": "默认"},
            {"value": "price", "label": "价格"},
            {"value": "sales", "label": "销量"},
            {"value": "rating", "label": "评分"},
        ],
        "role_data_scope": [
            {"value": "all", "label": "全局"},
            {"value": "department", "label": "本部门"},
            {"value": "self", "label": "仅本人"},
        ],
        "procurement_alert_status": [
            {"value": "pending", "label": "待处理", "tag": "warning"},
            {"value": "acknowledged", "label": "已确认", "tag": "info"},
            {"value": "requested", "label": "已发起采购", "tag": "success"},
            {"value": "resolved", "label": "已解除", "tag": "success"},
        ],
        "procurement_request_status": [
            {"value": "pending", "label": "待审核", "tag": "warning"},
            {"value": "approved", "label": "已通过", "tag": "success"},
            {"value": "rejected", "label": "已驳回", "tag": "danger"},
        ],
        "procurement_order_status": [
            {"value": "pending", "label": "待审批", "tag": "warning"},
            {"value": "approved", "label": "已审批", "tag": "success"},
            {"value": "ordered", "label": "采购中", "tag": "info"},
            {"value": "received", "label": "已到货", "tag": "success"},
        ],
        "procurement_receipt_status": [
            {"value": "pending", "label": "待核验", "tag": "warning"},
            {"value": "verified", "label": "已核验", "tag": "success"},
            {"value": "rejected", "label": "已驳回", "tag": "danger"},
        ],
        "coupon_type": [
            {"value": "amount", "label": "满减券"},
            {"value": "discount", "label": "折扣券"},
            {"value": "shipping", "label": "运费券"},
        ],
        "coupon_status": [
            {"value": "active", "label": "启用"},
            {"value": "inactive", "label": "停用"},
        ],
        "coupon_issue_status": [
            {"value": "unused", "label": "未使用"},
            {"value": "used", "label": "已使用"},
            {"value": "expired", "label": "已过期"},
        ],
        "campaign_status": [
            {"value": "draft", "label": "草稿"},
            {"value": "active", "label": "进行中"},
            {"value": "ended", "label": "已结束"},
        ],
    }


class DictUpdate(BaseModel):
    items: Any


async def _load_dicts(conn: AsyncConnection) -> dict | None:
    rows = (await conn.execute(select(app_dicts.c.dict_key, app_dicts.c.items_json))).all()
    if not rows:
        return None
    payload: dict[str, Any] = {}
    for key, items_json in rows:
        try:
            payload[str(key)] = json.loads(items_json)
        except Exception:
            payload[str(key)] = []
    return payload


async def _seed_dicts(conn: AsyncConnection, payload: dict) -> None:
    now = datetime.utcnow()
    rows = [
        {
            "dict_key": key,
            "items_json": json.dumps(value, ensure_ascii=False),
            "updated_at": now,
        }
        for key, value in payload.items()
    ]
    if rows:
        await conn.execute(insert(app_dicts), rows)


async def _ensure_dicts(conn: AsyncConnection) -> dict:
    payload = await _load_dicts(conn)
    if payload is not None:
        return payload
    payload = _dict_payload()
    await _seed_dicts(conn, payload)
    return payload


async def _upsert_dict(conn: AsyncConnection, dict_key: str, items: Any) -> None:
    now = datetime.utcnow()
    items_json = json.dumps(items, ensure_ascii=False)
    exists = (await conn.execute(select(app_dicts.c.id).where(app_dicts.c.dict_key == dict_key).limit(1))).first()
    if exists:
        await conn.execute(
            update(app_dicts)
            .where(app_dicts.c.dict_key == dict_key)
            .values(items_json=items_json, updated_at=now)
        )
    else:
        await conn.execute(
            insert(app_dicts).values(dict_key=dict_key, items_json=items_json, updated_at=now)
        )


@public_router.get("")
async def get_public_dicts(conn: AsyncConnection = Depends(get_db)) -> dict:
    payload = await _ensure_dicts(conn)
    return {"ok": True, "data": jsonable_encoder(payload)}


@admin_router.get("/dicts")
async def get_admin_dicts(
    _admin=Depends(get_current_admin),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    payload = await _ensure_dicts(conn)
    return {"ok": True, "data": jsonable_encoder(payload)}


@admin_router.put("/dicts/{dict_key}")
async def update_admin_dict(
    dict_key: str,
    payload: DictUpdate,
    _admin=Depends(get_current_admin),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    await _upsert_dict(conn, dict_key, payload.items)
    return {"ok": True, "data": {dict_key: payload.items}}
