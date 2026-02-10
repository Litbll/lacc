from __future__ import annotations

from datetime import datetime

from sqlalchemy import select, update, insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.tables import procurement_alerts, procurement_category_rules, products


async def sync_procurement_alert(
    conn: AsyncConnection,
    *,
    product_id: int,
    current_stock: int,
) -> None:
    product_row = (
        await conn.execute(select(products.c.category).where(products.c.id == product_id).limit(1))
    ).first()
    if not product_row:
        return
    category_code = str(product_row[0])

    rule = (
        await conn.execute(
            select(procurement_category_rules).where(procurement_category_rules.c.category_code == category_code)
        )
    ).mappings().first()
    if not rule:
        return
    threshold = int(rule.get("threshold") or 0)
    if threshold <= 0:
        return

    now = datetime.utcnow()
    alert_row = (
        await conn.execute(
            select(procurement_alerts)
            .where(
                procurement_alerts.c.product_id == product_id,
                procurement_alerts.c.status.in_(["pending", "acknowledged", "requested"]),
            )
            .order_by(procurement_alerts.c.id.desc())
            .limit(1)
        )
    ).mappings().first()

    if current_stock < threshold:
        if alert_row:
            await conn.execute(
                update(procurement_alerts)
                .where(procurement_alerts.c.id == alert_row["id"])
                .values(current_stock=current_stock, threshold=threshold, updated_at=now)
            )
        else:
            await conn.execute(
                insert(procurement_alerts).values(
                    category_code=category_code,
                    product_id=product_id,
                    current_stock=current_stock,
                    threshold=threshold,
                    status="pending",
                    created_at=now,
                    updated_at=now,
                )
            )
    else:
        if alert_row:
            await conn.execute(
                update(procurement_alerts)
                .where(procurement_alerts.c.id == alert_row["id"])
                .values(status="resolved", updated_at=now)
            )
