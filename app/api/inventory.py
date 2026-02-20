from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import and_, desc, select
from sqlalchemy.ext.asyncio import AsyncConnection
from app.core.rbac import require_permissions
from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import delivery_point_inventory, delivery_points, inventory_flows, products, product_categories
from app.services.inventory_service import InventoryDelta, apply_inventory_delta
router = APIRouter(prefix="/inventory", tags=["inventory"])
class InventoryAdjustRequest(BaseModel):
    delivery_point_id: int
    product_id: int
    type: str = Field(..., description="in/out/adjust")
    quantity: int = Field(..., gt=0)
    remarks: str | None = None
@router.get("/point/{delivery_point_id}")
async def list_point_inventory(
    delivery_point_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["inventory:read"])),
) -> dict:
    result = await conn.execute(
        select(
            delivery_point_inventory.c.id,
            delivery_point_inventory.c.delivery_point_id,
            delivery_point_inventory.c.product_id,
            delivery_point_inventory.c.on_hand,
            delivery_point_inventory.c.reserved,
            products.c.name.label("product_name"),
            products.c.category.label("product_category"),
            product_categories.c.name.label("product_category_name"),
        )
        .select_from(
            delivery_point_inventory.join(products, delivery_point_inventory.c.product_id == products.c.id).outerjoin(
                product_categories, products.c.category == product_categories.c.code
            )
        )
        .where(delivery_point_inventory.c.delivery_point_id == delivery_point_id)
        .order_by(products.c.id)
    )
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}
@router.get("/flows")
async def list_flows(
    delivery_point_id: int | None = None,
    product_id: int | None = None,
    limit: int = 100,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["inventory:read"])),
) -> dict:
    query = select(inventory_flows)
    conditions = []
    if delivery_point_id is not None:
        conditions.append(inventory_flows.c.delivery_point_id == delivery_point_id)
    if product_id is not None:
        conditions.append(inventory_flows.c.product_id == product_id)
    if conditions:
        query = query.where(and_(*conditions))
    result = await conn.execute(query.order_by(desc(inventory_flows.c.created_at)).offset(offset).limit(limit))
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}
@router.get("/{product_id:int}")
async def get_product_inventory(
    product_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["inventory:read"])),
) -> dict:
    result = await conn.execute(select(products.c.id, products.c.name).where(products.c.id == product_id).limit(1))
    product = result.mappings().first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    result = await conn.execute(
        select(
            delivery_point_inventory.c.delivery_point_id,
            delivery_points.c.name.label("delivery_point_name"),
            delivery_point_inventory.c.on_hand,
            delivery_point_inventory.c.reserved,
        )
        .select_from(
            delivery_point_inventory.join(
                delivery_points, delivery_point_inventory.c.delivery_point_id == delivery_points.c.id
            )
        )
        .where(delivery_point_inventory.c.product_id == product_id)
        .order_by(delivery_point_inventory.c.delivery_point_id)
    )
    rows = result.mappings().all()
    total_on_hand = sum(int(r["on_hand"]) for r in rows)
    total_reserved = sum(int(r["reserved"]) for r in rows)
    return {
        "ok": True,
        "data": jsonable_encoder(
            {
                "product": product,
                "total_on_hand": total_on_hand,
                "total_reserved": total_reserved,
                "by_delivery_point": rows,
            }
        ),
    }
@router.post("/adjust")
async def adjust_inventory(
    payload: InventoryAdjustRequest,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["inventory:adjust"])),
) -> dict:
    result = await conn.execute(select(products.c.id).where(products.c.id == payload.product_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="商品不存在")
    if payload.type not in {"in", "out", "adjust"}:
        raise HTTPException(status_code=422, detail="无效的类型")
    if payload.type == "in":
        delta = InventoryDelta(on_hand_delta=payload.quantity, reserved_delta=0)
        flow_type = "in"
    elif payload.type == "out":
        delta = InventoryDelta(on_hand_delta=-payload.quantity, reserved_delta=0)
        flow_type = "out"
    else:
        delta = InventoryDelta(on_hand_delta=payload.quantity, reserved_delta=0)
        flow_type = "adjust"
    try:
        flow = await apply_inventory_delta(
            conn,
            delivery_point_id=payload.delivery_point_id,
            product_id=payload.product_id,
            delta=delta,
            flow_type=flow_type,
            source_order_id=None,
            remarks=payload.remarks,
        )
    except ValueError as e:
        if str(e) in {"insufficient_inventory", "reserved_exceeds_on_hand"}:
            raise HTTPException(status_code=409, detail=str(e))
        raise
    flow["at"] = datetime.utcnow()
    return {"ok": True, "data": jsonable_encoder(flow)}
