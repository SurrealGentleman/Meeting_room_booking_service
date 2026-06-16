from datetime import date

from app.repositories.bookings import BookingRepository
from app.repositories.rooms import RoomRepository
from app.schemas.room import RoomAvailability
from app.schemas.time_slot import TimeSlotAvailability


class AvailabilityService:
    def __init__(
        self,
        rooms: RoomRepository,
        bookings: BookingRepository,
    ) -> None:
        self.rooms = rooms
        self.bookings = bookings

    def get_rooms_availability(self, booking_date: date) -> list[RoomAvailability]:
        rooms = self.rooms.list_active_with_slots()
        active_bookings = self.bookings.list_active_by_date(booking_date)
        bookings_by_slot = {
            (booking.room_id, booking.time_slot_id): booking for booking in active_bookings
        }

        result: list[RoomAvailability] = []
        for room in rooms:
            slots = []
            active_slots = sorted(
                (slot for slot in room.time_slots if slot.is_active),
                key=lambda slot: slot.start_time,
            )

            for slot in active_slots:
                booking = bookings_by_slot.get((room.id, slot.id))
                slots.append(
                    TimeSlotAvailability(
                        id=slot.id,
                        start_time=slot.start_time,
                        end_time=slot.end_time,
                        is_available=booking is None,
                        booking_id=booking.id if booking is not None else None,
                    )
                )

            result.append(
                RoomAvailability(
                    id=room.id,
                    name=room.name,
                    capacity=room.capacity,
                    slots=slots,
                )
            )

        return result
