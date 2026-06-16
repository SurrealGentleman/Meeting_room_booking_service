from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Room


class RoomRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_active(self) -> list[Room]:
        statement = (
            select(Room)
            .where(Room.is_active.is_(True))
            .order_by(Room.name)
        )
        return list(self.db.scalars(statement).all())

    def get_by_id(self, room_id: int) -> Room | None:
        return self.db.get(Room, room_id)

    def get_active_by_id(self, room_id: int) -> Room | None:
        statement = select(Room).where(
            Room.id == room_id,
            Room.is_active.is_(True),
        )
        return self.db.scalar(statement)

    def get_active_with_slots(self, room_id: int) -> Room | None:
        statement = (
            select(Room)
            .options(selectinload(Room.time_slots))
            .where(Room.id == room_id, Room.is_active.is_(True))
        )
        return self.db.scalar(statement)

    def list_active_with_slots(self) -> list[Room]:
        statement = (
            select(Room)
            .options(selectinload(Room.time_slots))
            .where(Room.is_active.is_(True))
            .order_by(Room.name)
        )
        return list(self.db.scalars(statement).all())

    def create(self, *, name: str, capacity: int, description: str | None) -> Room:
        room = Room(name=name, capacity=capacity, description=description)
        self.db.add(room)
        self.db.flush()
        self.db.refresh(room)
        return room
