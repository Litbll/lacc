from datetime import datetime

from pydantic import BaseModel, Field


class DroneOut(BaseModel):
    id: int
    drone_code: str
    sn_code: str
    status: str
    battery_pct: int
    payload_capacity_kg: float
    lat: float | None
    lng: float | None
    altitude_m: float | None
    speed_mps: float | None
    last_seen_at: datetime | None

    class Config:
        from_attributes = True


class DroneUpdate(BaseModel):
    status: str | None = None
    battery_pct: int | None = Field(default=None, ge=0, le=100)
    lat: float | None = None
    lng: float | None = None
    altitude_m: float | None = None
    speed_mps: float | None = None


class DroneCreate(BaseModel):
    drone_code: str = Field(..., min_length=1, max_length=32)
    sn_code: str = Field(..., min_length=1, max_length=64)
    status: str = Field("idle", min_length=1, max_length=24)
    battery_pct: int = Field(100, ge=0, le=100)
    payload_capacity_kg: float = Field(1, ge=0)
    lat: float | None = None
    lng: float | None = None
    altitude_m: float | None = None
    speed_mps: float | None = None


class TelemetryCreate(BaseModel):
    order_id: int | None = None
    lat: float
    lng: float
    altitude_m: float
    speed_mps: float
    battery_pct: int = Field(..., ge=0, le=100)
    temperature_c: float
    humidity_pct: int = Field(..., ge=0, le=100)
    recorded_at: datetime


class TelemetryOut(BaseModel):
    id: int
    drone_id: int
    order_id: int | None
    lat: float
    lng: float
    altitude_m: float
    speed_mps: float
    battery_pct: int
    temperature_c: float
    humidity_pct: int
    recorded_at: datetime

    class Config:
        from_attributes = True


class ManualDispatch(BaseModel):
    lat: float
    lng: float
    altitude_m: float | None = Field(default=None, description="Optional target altitude")
    speed_mps: float | None = Field(default=None, description="Optional target speed")
