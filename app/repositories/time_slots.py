from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import TimeSlot


class TimeSlotRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, time_slot_id: int) -> TimeSlot | None:
        return self.db.get(TimeSlot, time_slot_id)

    def get_active_by_id(self, time_slot_id: int) -> TimeSlot | None:
        statement = select(TimeSlot).where(
            TimeSlot.id == time_slot_id,
            TimeSlot.is_active.is_(True),
        )
        return self.db.scalar(statement)
