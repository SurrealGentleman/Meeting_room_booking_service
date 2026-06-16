from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class BookingCreate(BaseModel):
    room_id: int
    time_slot_id: int
    booking_date: date


class BookingRead(BaseModel):
    id: int
    user_id: int
    room_id: int
    time_slot_id: int
    booking_date: date
    status: str
    created_at: datetime
    cancelled_at: datetime | None
    cancelled_by_user_id: int | None

    model_config = ConfigDict(from_attributes=True)
