from datetime import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models import Room, TimeSlot, User

DEFAULT_USERS = [
    {"login": "admin", "password": "admin123", "role": "admin"},
    {"login": "employee1", "password": "employee123", "role": "employee"},
    {"login": "employee2", "password": "employee123", "role": "employee"},
]

DEFAULT_ROOMS = [
    {"name": "Alpha", "capacity": 4, "description": "Small meeting room"},
    {"name": "Beta", "capacity": 8, "description": "Team meeting room"},
    {"name": "Gamma", "capacity": 12, "description": "Large meeting room"},
]

DEFAULT_SLOTS = [
    (time(9, 0), time(11, 0)),
    (time(11, 0), time(13, 0)),
    (time(13, 0), time(16, 0)),
    (time(16, 0), time(18, 0)),
]


def seed_users(db: Session) -> None:
    for user_data in DEFAULT_USERS:
        user = db.scalar(select(User).where(User.login == user_data["login"]))
        if user is not None:
            continue

        db.add(
            User(
                login=user_data["login"],
                hashed_password=get_password_hash(user_data["password"]),
                role=user_data["role"],
            )
        )


def seed_rooms_and_slots(db: Session) -> None:
    for room_data in DEFAULT_ROOMS:
        room = db.scalar(select(Room).where(Room.name == room_data["name"]))
        if room is None:
            room = Room(**room_data)
            db.add(room)
            db.flush()

        for start_time, end_time in DEFAULT_SLOTS:
            slot = db.scalar(
                select(TimeSlot).where(
                    TimeSlot.room_id == room.id,
                    TimeSlot.start_time == start_time,
                    TimeSlot.end_time == end_time,
                )
            )
            if slot is None:
                db.add(
                    TimeSlot(
                        room_id=room.id,
                        start_time=start_time,
                        end_time=end_time,
                    )
                )


def seed_database() -> None:
    db = SessionLocal()
    try:
        seed_users(db)
        seed_rooms_and_slots(db)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
