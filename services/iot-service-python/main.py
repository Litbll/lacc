from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

app = FastAPI(title="iot-service-python", version="0.1.0")


def _get_database_url() -> str:
    return os.getenv("DATABASE_URL", "mysql+asyncmy://root:1234@mysql:3306/yszc")


engine: AsyncEngine = create_async_engine(_get_database_url(), pool_pre_ping=True)


@app.get("/health")
async def health() -> dict[str, Any]:
    return {"status": "ok"}


class TelemetryIn(BaseModel):
    lat: float
    lng: float
    altitude_m: float
    speed_mps: float
    battery_pct: int = Field(ge=0, le=100)
    temperature_c: float
    humidity_pct: int = Field(ge=0, le=100)
    order_id: int | None = None


@app.post("/api/v1/iot/drones/{drone_id}/telemetry")
async def ingest(drone_id: int, payload: TelemetryIn) -> dict[str, Any]:
    recorded_at = datetime.now(timezone.utc).replace(tzinfo=None)

    async with engine.begin() as conn:
        drone_exists = (await conn.execute(text("SELECT id FROM drones WHERE id = :id"), {"id": drone_id})).mappings().first()
        if not drone_exists:
            raise HTTPException(status_code=404, detail="Drone not found")

        await conn.execute(
            text(
                """
                INSERT INTO drone_telemetry
                  (drone_id, order_id, lat, lng, altitude_m, speed_mps, battery_pct, temperature_c, humidity_pct, recorded_at)
                VALUES
                  (:drone_id, :order_id, :lat, :lng, :altitude_m, :speed_mps, :battery_pct, :temperature_c, :humidity_pct, :recorded_at)
                """
            ),
            {
                "drone_id": drone_id,
                "order_id": payload.order_id,
                "lat": payload.lat,
                "lng": payload.lng,
                "altitude_m": payload.altitude_m,
                "speed_mps": payload.speed_mps,
                "battery_pct": payload.battery_pct,
                "temperature_c": payload.temperature_c,
                "humidity_pct": payload.humidity_pct,
                "recorded_at": recorded_at,
            },
        )
        await conn.execute(
            text(
                """
                UPDATE drones
                SET lat = :lat, lng = :lng, altitude_m = :altitude_m, speed_mps = :speed_mps,
                    battery_pct = :battery_pct, last_seen_at = :last_seen_at
                WHERE id = :id
                """
            ),
            {
                "id": drone_id,
                "lat": payload.lat,
                "lng": payload.lng,
                "altitude_m": payload.altitude_m,
                "speed_mps": payload.speed_mps,
                "battery_pct": payload.battery_pct,
                "last_seen_at": recorded_at,
            },
        )

    return {"status": "ok", "drone_id": drone_id, "recorded_at": recorded_at.isoformat()}
