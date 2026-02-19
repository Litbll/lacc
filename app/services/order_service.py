import random
from datetime import datetime

from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import coupon_issues, coupon_templates, order_items, orders, products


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
    coupon_issue_id: int | None = None,
) -> dict:
    built_items = await build_order_items(conn, items)
    subtotal = round(sum(i["total_price"] for i in built_items), 2)
    discount_amount = 0.0
    coupon_issue = None

    if coupon_issue_id is not None:
        issue_row = (
            await conn.execute(
                select(
                    coupon_issues.c.id,
                    coupon_issues.c.user_id,
                    coupon_issues.c.status,
                    coupon_issues.c.expires_at,
                    coupon_templates.c.id.label("template_id"),
                    coupon_templates.c.coupon_type,
                    coupon_templates.c.value,
                    coupon_templates.c.min_spend,
                    coupon_templates.c.max_discount,
                    coupon_templates.c.status.label("template_status"),
                    coupon_templates.c.start_at,
                    coupon_templates.c.end_at,
                )
                .select_from(coupon_issues.join(coupon_templates, coupon_templates.c.id == coupon_issues.c.template_id))
                .where(coupon_issues.c.id == coupon_issue_id)
                .limit(1)
            )
        ).mappings().first()
        if not issue_row:
            raise ValueError("coupon_not_found")
        if int(issue_row["user_id"]) != int(user_id):
            raise ValueError("coupon_not_owned")
        if str(issue_row["status"]) != "unused":
            raise ValueError("coupon_used")
        if issue_row.get("expires_at") and issue_row["expires_at"] < datetime.utcnow():
            raise ValueError("coupon_expired")
        if str(issue_row["template_status"]) != "active":
            raise ValueError("coupon_inactive")
        if issue_row.get("start_at") and issue_row["start_at"] > datetime.utcnow():
            raise ValueError("coupon_not_started")
        if issue_row.get("end_at") and issue_row["end_at"] < datetime.utcnow():
            raise ValueError("coupon_expired")

        min_spend = float(issue_row["min_spend"] or 0.0)
        if subtotal < min_spend:
            raise ValueError("coupon_min_spend")

        coupon_type = str(issue_row["coupon_type"])
        value = float(issue_row["value"] or 0.0)
        if coupon_type == "amount":
            discount_amount = value
        elif coupon_type == "discount":
            rate = value
            if rate > 1:
                rate = rate / 100.0
            discount_amount = subtotal * max(0.0, min(1.0, 1 - rate))
        elif coupon_type == "shipping":
            discount_amount = min(delivery_fee, value)
        else:
            discount_amount = 0.0

        max_discount = issue_row.get("max_discount")
        if max_discount is not None:
            discount_amount = min(discount_amount, float(max_discount))

        discount_amount = round(max(0.0, discount_amount), 2)
        coupon_issue = issue_row

    total_price = round(subtotal + delivery_fee - discount_amount, 2)
    if total_price < 0:
        total_price = 0.0

    order_payload = {
        "order_no": generate_order_no(),
        "user_id": user_id,
        "appointment_slot_id": appointment_slot["id"],
        "status": "created",
        "cold_chain_type": cold_chain_type,
        "payment_method": payment_method,
        "delivery_fee": delivery_fee,
        "discount_amount": discount_amount,
        "coupon_issue_id": coupon_issue_id,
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
        # Lock Inventory (Deduct immediately)
        for item in built_items:
            await conn.execute(
                update(products)
                .where(products.c.id == item["product_id"])
                .values(stock=products.c.stock - item["quantity"])
            )

    if coupon_issue is not None:
        await conn.execute(
            update(coupon_issues)
            .where(coupon_issues.c.id == coupon_issue_id)
            .values(status="used", used_at=datetime.utcnow(), order_id=order_id)
        )
        await conn.execute(
            update(coupon_templates)
            .where(coupon_templates.c.id == int(coupon_issue["template_id"]))
            .values(used_count=coupon_templates.c.used_count + 1)
        )

    return {"id": order_id, **order_payload}
