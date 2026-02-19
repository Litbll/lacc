from datetime import datetime

from pydantic import BaseModel


class RoutePointOut(BaseModel):
    seq: int
    lat: float
    lng: float

    class Config:
        from_attributes = True


class RouteOut(BaseModel):
    id: int
    order_id: int
    drone_id: int
    status: str
    total_distance_m: float
    eta_minutes: int
    created_at: datetime
    points: list[RoutePointOut]

    class Config:
        from_attributes = True
