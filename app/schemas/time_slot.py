from datetime import time

from pydantic import BaseModel, ConfigDict


class TimeSlotRead(BaseModel):
    id: int
    room_id: int
    start_time: time
    end_time: time
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class TimeSlotAvailability(BaseModel):
    id: int
    start_time: time
    end_time: time
    is_available: bool
    booking_id: int | None = None
