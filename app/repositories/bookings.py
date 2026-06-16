from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Booking


class BookingRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        user_id: int,
        room_id: int,
        time_slot_id: int,
        booking_date: date,
    ) -> Booking:
        booking = Booking(
            user_id=user_id,
            room_id=room_id,
            time_slot_id=time_slot_id,
            booking_date=booking_date,
        )
        self.db.add(booking)
        self.db.flush()
        self.db.refresh(booking)
        return booking

    def get_by_id(self, booking_id: int) -> Booking | None:
        return self.db.get(Booking, booking_id)

    def list_by_user(self, user_id: int) -> list[Booking]:
        statement = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booking_date.desc(), Booking.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    def list_filtered(
        self,
        *,
        booking_date: date | None = None,
        room_id: int | None = None,
        user_id: int | None = None,
        status: str | None = None,
    ) -> list[Booking]:
        statement = select(Booking)

        if booking_date is not None:
            statement = statement.where(Booking.booking_date == booking_date)
        if room_id is not None:
            statement = statement.where(Booking.room_id == room_id)
        if user_id is not None:
            statement = statement.where(Booking.user_id == user_id)
        if status is not None:
            statement = statement.where(Booking.status == status)

        statement = statement.order_by(
            Booking.booking_date.desc(),
            Booking.created_at.desc(),
        )
        return list(self.db.scalars(statement).all())

    def list_active_by_date(self, booking_date: date) -> list[Booking]:
        statement = select(Booking).where(
            Booking.booking_date == booking_date,
            Booking.status == "active",
        )
        return list(self.db.scalars(statement).all())

    def get_active_for_slot(
        self,
        *,
        room_id: int,
        time_slot_id: int,
        booking_date: date,
    ) -> Booking | None:
        statement = select(Booking).where(
            Booking.room_id == room_id,
            Booking.time_slot_id == time_slot_id,
            Booking.booking_date == booking_date,
            Booking.status == "active",
        )
        return self.db.scalar(statement)
