from datetime import date, datetime

from pydantic import BaseModel


class AppointmentSlotOut(BaseModel):
    id: int
    slot_date: date
    start_time: datetime
    end_time: datetime
    capacity: int
    remaining: int
    recommended: str

    class Config:
        from_attributes = True


class AppointmentAvailabilityOut(BaseModel):
    date: date
    slots: list[AppointmentSlotOut]
