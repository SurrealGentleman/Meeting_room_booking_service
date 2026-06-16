from datetime import date

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import User
from app.repositories.bookings import BookingRepository
from app.repositories.rooms import RoomRepository
from app.repositories.time_slots import TimeSlotRepository
from app.schemas.booking import BookingCreate
from app.services.bookings import BookingService


def test_booking_rejects_slot_from_another_room(db_session: Session) -> None:
    user = db_session.get(User, 2)
    service = BookingService(
        BookingRepository(db_session),
        RoomRepository(db_session),
        TimeSlotRepository(db_session),
    )

    with pytest.raises(HTTPException) as exc:
        service.create_booking(
            BookingCreate(
                room_id=1,
                time_slot_id=3,
                booking_date=date(2026, 6, 20),
            ),
            user,
        )

    assert exc.value.status_code == 400
