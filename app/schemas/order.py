from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.address import AddressCreate


class OrderItemInput(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)


class OrderCreateRequest(BaseModel):
    user_id: int | None = None
    items: list[OrderItemInput]
    address_id: int
    appointment_slot_id: int
    cold_chain_type: str = "standard"
    payment_method: str = "online"
    notes: str | None = None
    coupon_issue_id: int | None = None


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float
    total_price: float
    cold_chain_type: str

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    order_no: str
    user_id: int
    status: str
    cold_chain_type: str
    payment_method: str
    delivery_fee: float
    discount_amount: float | None = None
    coupon_issue_id: int | None = None
    total_price: float
    notes: str | None
    eta_at: datetime | None
    ship_name: str
    ship_phone: str
    ship_city: str
    ship_district: str
    ship_detail: str
    ship_lat: float
    ship_lng: float
    created_at: datetime
    items: list[OrderItemOut]

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: str


class TrackingUpdateRequest(BaseModel):
    lat: float
    lng: float
    altitude_m: float
    speed_mps: float
    battery_pct: int = Field(..., ge=0, le=100)
    temperature_c: float
    humidity_pct: int = Field(..., ge=0, le=100)


class TrackingOut(BaseModel):
    order_id: int
    status: str
    eta_minutes: int | None
    eta_at: datetime | None = None
    temperature_c: float
    humidity_pct: int
    drone: dict | None
    route: list[dict]
    origin: dict | None = None
    destination: dict | None = None
    alerts: list[dict]
    last_update: datetime


class OrderDeliveryProof(BaseModel):
    photo_url: str
