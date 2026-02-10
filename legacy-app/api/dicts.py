from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder

from app.core.security import get_current_admin

public_router = APIRouter(prefix="/dicts", tags=["dicts"])
admin_router = APIRouter(prefix="/admin", tags=["admin"])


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
            {"value": "idle", "label": "待命"},
            {"value": "in_flight", "label": "在飞"},
            {"value": "maintenance", "label": "维护"},
            {"value": "offline", "label": "离线"},
        ],
        "delivery_point_status": [
            {"value": "active", "label": "启用"},
            {"value": "inactive", "label": "停用"},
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
    }


@public_router.get("")
async def get_public_dicts() -> dict:
    return {"ok": True, "data": jsonable_encoder(_dict_payload())}


@admin_router.get("/dicts")
async def get_admin_dicts(_admin=Depends(get_current_admin)) -> dict:
    return {"ok": True, "data": jsonable_encoder(_dict_payload())}
