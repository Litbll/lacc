from pydantic import BaseModel, Field


class PaymentInitiateRequest(BaseModel):
    order_id: int
    method: str = Field(..., min_length=1, max_length=16)
    idempotency_key: str | None = Field(None, max_length=64)


class PaymentActionResponse(BaseModel):
    id: int
    order_id: int
    amount: float
    method: str
    status: str
    idempotency_key: str | None
    created_at: str
    updated_at: str
