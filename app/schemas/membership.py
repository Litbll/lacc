from pydantic import BaseModel


class MembershipOut(BaseModel):
    tier: str
    points: int
    annual_spend: float
