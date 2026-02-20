from pydantic import BaseModel


class ProductOut(BaseModel):
    id: int
    name: str
    category: str
    price: float
    stock: int
    cold_chain_type: str
    rating: float
    sales: int
    description: str
    image_url: str | None = None
    weight: float = 0.5

    class Config:
        from_attributes = True
