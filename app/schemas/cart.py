from pydantic import BaseModel, Field


class CartAddRequest(BaseModel):
    user_id: int
    product_id: int
    quantity: int = Field(..., gt=0)


class CartItemOut(BaseModel):
    product_id: int
    name: str
    quantity: int
    unit_price: float


class CartOut(BaseModel):
    user_id: int
    items: list[CartItemOut]
