from pydantic import BaseModel


class AddressCreate(BaseModel):
    name: str
    phone: str
    city: str
    district: str
    detail: str
    lat: float
    lng: float


class AddressOut(AddressCreate):
    id: int

    class Config:
        from_attributes = True
