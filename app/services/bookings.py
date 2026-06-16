from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.models import Booking, User
from app.repositories.bookings import BookingRepository
from app.repositories.rooms import RoomRepository
from app.repositories.time_slots import TimeSlotRepository
from app.schemas.booking import BookingCreate


class BookingService:
    def __init__(
        self,
        bookings: BookingRepository,
        rooms: RoomRepository,
        time_slots: TimeSlotRepository,
    ) -> None:
        self.bookings = bookings
        self.rooms = rooms
        self.time_slots = time_slots

    def create_booking(self, booking_in: BookingCreate, current_user: User) -> Booking:
        room = self.rooms.get_active_by_id(booking_in.room_id)
        if room is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Room not found",
            )

        slot = self.time_slots.get_active_by_id(booking_in.time_slot_id)
        if slot is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Time slot not found",
            )

        if slot.room_id != room.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Time slot does not belong to this room",
            )

        if (
            self.bookings.get_active_for_slot(
                room_id=booking_in.room_id,
                time_slot_id=booking_in.time_slot_id,
                booking_date=booking_in.booking_date,
            )
            is not None
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Time slot is already booked",
            )

        try:
            return self.bookings.create(
                user_id=current_user.id,
                room_id=booking_in.room_id,
                time_slot_id=booking_in.time_slot_id,
                booking_date=booking_in.booking_date,
            )
        except IntegrityError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Time slot is already booked",
            ) from exc

    def get_booking_for_user(self, booking_id: int, current_user: User) -> Booking:
        booking = self.bookings.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found",
            )

        if current_user.role != "admin" and booking.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access to this booking is forbidden",
            )

        return booking

    def cancel_booking(self, booking_id: int, current_user: User) -> Booking:
        booking = self.get_booking_for_user(booking_id, current_user)

        if booking.status == "cancelled":
            return booking

        booking.status = "cancelled"
        booking.cancelled_at = datetime.now(timezone.utc)
        booking.cancelled_by_user_id = current_user.id
        return booking
