from __future__ import annotations

import math
import os
import time
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import bindparam, text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

app = FastAPI(title="route-service-python", version="0.1.0")


def _get_database_url() -> str:
    return os.getenv("DATABASE_URL", "mysql+asyncmy://root:1234@mysql:3306/yszc")


def _get_engine() -> AsyncEngine:
    return create_async_engine(_get_database_url(), pool_pre_ping=True)


engine = _get_engine()


@app.get("/health")
async def health() -> dict[str, Any]:
    return {"status": "ok"}


def _haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


@app.get("/api/v1/routes/plan")
async def plan_route(order_ids: str = Query(..., description="Comma separated order ids")) -> dict[str, Any]:
    ids: list[int] = []
    for part in order_ids.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            ids.append(int(part))
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid order_ids") from exc
    if not ids:
        raise HTTPException(status_code=400, detail="order_ids required")

    async with engine.connect() as conn:
        order_row = (await conn.execute(
            text(
                """
                SELECT id, ship_lat, ship_lng, origin_delivery_point_id
                FROM orders
                WHERE id = :id
                """
            ),
            {"id": ids[0]},
        )).mappings().first()
        if not order_row:
            raise HTTPException(status_code=404, detail=f"Order {ids[0]} not found")

        origin = None
        if order_row["origin_delivery_point_id"] is not None:
            origin = (await conn.execute(
                text("SELECT id, lat, lng FROM delivery_points WHERE id = :id"),
                {"id": order_row["origin_delivery_point_id"]},
            )).mappings().first()

        dest_stmt = (
            text(
                """
                SELECT id, ship_lat, ship_lng
                FROM orders
                WHERE id IN :ids
                ORDER BY id
                """
            )
            .bindparams(bindparam("ids", expanding=True))
        )
        dest_rows = (await conn.execute(dest_rows_stmt, {"ids": ids})).mappings().all()

    # Destination waypoints
    for row in dest_rows:
        waypoints.append({"seq": seq, "lat": float(row["ship_lat"]), "lng": float(row["ship_lng"])})
        seq += 1

    total_distance_m = 0.0
    for i in range(1, len(waypoints)):
        total_distance_m += _haversine_m(
            waypoints[i - 1]["lat"],
            waypoints[i - 1]["lng"],
            waypoints[i]["lat"],
            waypoints[i]["lng"],
        )

    speed_mps = 15.0
    eta_minutes = max(1, int(math.ceil(total_distance_m / speed_mps / 60.0)))

    # Persist the route
    async with engine.begin() as conn:
        res = await conn.execute(
            text(
                """
                INSERT INTO routes (order_id, drone_id, status, total_distance_m, eta_minutes, created_at, updated_at)
                VALUES (:order_id, :drone_id, :status, :dist, :eta, NOW(), NOW())
                """
            ),
            {
                "order_id": ids[0],
                "drone_id": 1,  # Mock drone_id for now
                "status": "PLANNED",
                "dist": total_distance_m,
                "eta": eta_minutes,
            },
        )
        route_id = res.lastrowid

        for wp in waypoints:
            await conn.execute(
                text(
                    """
                    INSERT INTO route_points (route_id, seq, lat, lng)
                    VALUES (:rid, :seq, :lat, :lng)
                    """
                ),
                {"rid": route_id, "seq": wp["seq"], "lat": wp["lat"], "lng": wp["lng"]},
            )

    return {
        "route_id": route_id,
        "eta_minutes": eta_minutes,
        "waypoints": waypoints,
        "total_distance_m": total_distance_m,
    }
