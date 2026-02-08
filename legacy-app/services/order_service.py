import random
from datetime import datetime

from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import order_items, orders, products


def generate_order_no() -> str:
    return datetime.utcnow().strftime("%Y%m%d%H%M%S") + str(random.randint(1000, 9999))


def compute_eta(slot) -> datetime:
    return slot["start_time"].replace(minute=30)


async def build_order_items(conn: AsyncConnection, items: list[dict]) -> list[dict]:
    built: list[dict] = []
    for item in items:
        result = await conn.execute(
            select(products)
            .where(products.c.id == item["product_id"])
            .limit(1)
        )
        product = result.mappings().first()
        if not product:
            raise ValueError("product_not_found")

        line_total = round(float(product["price"]) * item["quantity"], 2)
        built.append(
            {
                "product_id": product["id"],
                "name": product["name"],
                "quantity": item["quantity"],
                "unit_price": float(product["price"]),
                "total_price": line_total,
                "cold_chain_type": product["cold_chain_type"],
            }
        )
    return built


async def create_order(
    conn: AsyncConnection,
    user_id: int,
    appointment_slot,
    address: dict,
    items: list[dict],
    cold_chain_type: str,
    payment_method: str,
    delivery_fee: float,
    notes: str | None,
) -> dict:
    built_items = await build_order_items(conn, items)
    total_price = round(sum(i["total_price"] for i in built_items) + delivery_fee, 2)

    order_payload = {
        "order_no": generate_order_no(),
        "user_id": user_id,
        "appointment_slot_id": appointment_slot["id"],
        "status": "created",
        "cold_chain_type": cold_chain_type,
        "payment_method": payment_method,
        "delivery_fee": delivery_fee,
        "total_price": total_price,
        "notes": notes,
        "eta_at": compute_eta(appointment_slot),
        "ship_name": address["name"],
        "ship_phone": address["phone"],
        "ship_city": address["city"],
        "ship_district": address["district"],
        "ship_detail": address["detail"],
        "ship_lat": address["lat"],
        "ship_lng": address["lng"],
    }
    result = await conn.execute(insert(orders).values(**order_payload))
    order_id = result.lastrowid

    if built_items:
        await conn.execute(
            insert(order_items).values(
                [{"order_id": order_id, **item} for item in built_items]
            )
        )

    return {"id": order_id, **order_payload}
