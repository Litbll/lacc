from datetime import datetime

from pydantic import BaseModel, Field


class FeedbackCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str
    photos: list[str] | None = None


class FeedbackOut(BaseModel):
    id: int
    order_id: int
    user_id: int
    rating: int
    comment: str
    photos_json: str | None
    created_at: datetime

    class Config:
        from_attributes = True
