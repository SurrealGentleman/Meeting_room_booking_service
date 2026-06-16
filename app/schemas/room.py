from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.time_slot import TimeSlotAvailability, TimeSlotRead


class RoomRead(BaseModel):
    id: int
    name: str
    capacity: int
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RoomWithSlots(RoomRead):
    time_slots: list[TimeSlotRead]


class RoomCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    capacity: int = Field(gt=0)
    description: str | None = None


class RoomAvailability(BaseModel):
    id: int
    name: str
    capacity: int
    slots: list[TimeSlotAvailability]
