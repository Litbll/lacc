from __future__ import annotations

import os
from datetime import date
from typing import Any

from fastapi import FastAPI, Query
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

app = FastAPI(title="analytics-service-python", version="0.1.0")


def _get_database_url() -> str:
    return os.getenv("DATABASE_URL", "mysql+asyncmy://root:1234@mysql:3306/yszc")


engine: AsyncEngine = create_async_engine(_get_database_url(), pool_pre_ping=True)


@app.get("/health")
async def health() -> dict[str, Any]:
    return {"status": "ok"}


@app.get("/api/v1/analytics/kpi")
async def kpi(for_date: date | None = Query(None, alias="date")) -> dict[str, Any]:
    where = ""
    params: dict[str, Any] = {}
    if for_date is not None:
        where = "WHERE DATE(created_at) = :d"
        params["d"] = for_date

    async with engine.connect() as conn:
        orders_total = (await conn.execute(text(f"SELECT COUNT(*) AS c FROM orders {where}"), params)).mappings().one()[
            "c"
        ]
        orders_dispatched = (
            await conn.execute(
                text(f"SELECT COUNT(*) AS c FROM orders {where} " + ("AND " if where else "WHERE ") + "status = 'DISPATCHED'"),
                params,
            )
        ).mappings().one()["c"]
        revenue = (await conn.execute(text(f"SELECT COALESCE(SUM(total_price), 0) AS s FROM orders {where}"), params)).mappings().one()[
            "s"
        ]
        open_alerts = (await conn.execute(text("SELECT COUNT(*) AS c FROM cold_chain_alerts WHERE resolved_at IS NULL"))).mappings().one()[
            "c"
        ]
        drones = (await conn.execute(text("SELECT COUNT(*) AS c FROM drones"))).mappings().one()["c"]

    return {
        "date": str(for_date) if for_date else None,
        "orders_total": int(orders_total),
        "orders_dispatched": int(orders_dispatched),
        "revenue": float(revenue),
        "open_alerts": int(open_alerts),
        "drones_total": int(drones),
    }
