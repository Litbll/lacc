from __future__ import annotations
from typing import Any
from dataclasses import dataclass
from datetime import datetime
from sqlalchemy import and_, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from sqlalchemy.dialects.mysql import insert as mysql_insert
from app.db.tables import delivery_point_inventory, inventory_flows
from app.services.procurement_service import sync_procurement_alert
@dataclass(frozen=True)
class InventoryDelta:
    on_hand_delta: int = 0
    reserved_delta: int = 0
def _now() -> datetime:
    return datetime.utcnow()
async def upsert_inventory_row(
    conn: AsyncConnection,
    *,
    delivery_point_id: int,
    product_id: int,
    on_hand: int | None = None,
    reserved: int | None = None,
) -> None:
    values = {"delivery_point_id": delivery_point_id, "product_id": product_id}
    if on_hand is not None:
        values["on_hand"] = on_hand
    if reserved is not None:
        values["reserved"] = reserved
    stmt = mysql_insert(delivery_point_inventory).values(**values)
    update_values: dict[str, Any] = {}
    if on_hand is not None:
        update_values["on_hand"] = stmt.inserted.on_hand
    if reserved is not None:
        update_values["reserved"] = stmt.inserted.reserved
    update_values["updated_at"] = _now()
    stmt = stmt.on_duplicate_key_update(**update_values)
    await conn.execute(stmt)
async def apply_inventory_delta(
    conn: AsyncConnection,
    *,
    delivery_point_id: int,
    product_id: int,
    delta: InventoryDelta,
    flow_type: str,
    source_order_id: int | None = None,
    remarks: str | None = None,
) -> dict:
    result = await conn.execute(
        select(delivery_point_inventory)
        .where(
            and_(
                delivery_point_inventory.c.delivery_point_id == delivery_point_id,
                delivery_point_inventory.c.product_id == product_id,
            )
        )
        .with_for_update()
    )
    row = result.mappings().first()
    if not row:
        await upsert_inventory_row(
            conn, delivery_point_id=delivery_point_id, product_id=product_id, on_hand=0, reserved=0
        )
        result = await conn.execute(
            select(delivery_point_inventory)
            .where(
                and_(
                    delivery_point_inventory.c.delivery_point_id == delivery_point_id,
                    delivery_point_inventory.c.product_id == product_id,
                )
            )
            .with_for_update()
        )
        row = result.mappings().first()
        if not row:
             raise ValueError("Inventory constraint initialization failed")
             
    row_dict = dict(row)
    new_on_hand = int(row_dict["on_hand"]) + int(delta.on_hand_delta)
    new_reserved = int(row_dict["reserved"]) + int(delta.reserved_delta)
    if new_on_hand < 0 or new_reserved < 0:
        raise ValueError("insufficient_inventory")
    if new_reserved > new_on_hand:
        raise ValueError("reserved_exceeds_on_hand")
    await conn.execute(
        update(delivery_point_inventory)
        .where(delivery_point_inventory.c.id == row_dict["id"])
        .values(on_hand=new_on_hand, reserved=new_reserved, updated_at=_now())
    )
    try:
        await sync_procurement_alert(conn, product_id=product_id, current_stock=new_on_hand)
    except Exception:
        pass
    flow_payload = {
        "delivery_point_id": delivery_point_id,
        "product_id": product_id,
        "flow_type": flow_type,
        "quantity": abs(int(delta.on_hand_delta) or int(delta.reserved_delta)),
        "source_order_id": source_order_id,
        "remarks": remarks,
        "created_at": _now(),
    }
    res = await conn.execute(mysql_insert(inventory_flows).values(**flow_payload))
    flow_payload["id"] = res.lastrowid
    return flow_payload
async def reserve_for_order(
    conn: AsyncConnection,
    *,
    delivery_point_id: int,
    order_id: int,
    items: list[dict],
) -> None:
    for item in items:
        qty = int(item["quantity"])
        await apply_inventory_delta(
            conn,
            delivery_point_id=delivery_point_id,
            product_id=int(item["product_id"]),
            delta=InventoryDelta(on_hand_delta=0, reserved_delta=qty),
            flow_type="reserve",
            source_order_id=order_id,
            remarks="reserve for order dispatch",
        )
async def confirm_out_for_order(
    conn: AsyncConnection,
    *,
    delivery_point_id: int,
    order_id: int,
    items: list[dict],
) -> None:
    for item in items:
        qty = int(item["quantity"])
        await apply_inventory_delta(
            conn,
            delivery_point_id=delivery_point_id,
            product_id=int(item["product_id"]),
            delta=InventoryDelta(on_hand_delta=-qty, reserved_delta=-qty),
            flow_type="out",
            source_order_id=order_id,
            remarks="confirm out on delivered",
        )
async def release_for_order(
    conn: AsyncConnection,
    *,
    delivery_point_id: int,
    order_id: int,
    items: list[dict],
) -> None:
    for item in items:
        qty = int(item["quantity"])
        await apply_inventory_delta(
            conn,
            delivery_point_id=delivery_point_id,
            product_id=int(item["product_id"]),
            delta=InventoryDelta(on_hand_delta=0, reserved_delta=-qty),
            flow_type="release",
            source_order_id=order_id,
            remarks="release reserved on cancel",
        )
