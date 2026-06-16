from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_admin
from app.models import User
from app.repositories.bookings import BookingRepository
from app.repositories.rooms import RoomRepository
from app.repositories.time_slots import TimeSlotRepository
from app.schemas.booking import BookingCreate, BookingRead
from app.services.bookings import BookingService

router = APIRouter(prefix="/bookings", tags=["bookings"])


def get_booking_service(db: Session) -> BookingService:
    return BookingService(BookingRepository(db), RoomRepository(db), TimeSlotRepository(db))


@router.post("", response_model=BookingRead, status_code=201)
def create_booking(booking_in: BookingCreate, 
                   current_user: User = Depends(get_current_user), 
                   db: Session = Depends(get_db)
                   ) -> object:
    service = get_booking_service(db)
    booking = service.create_booking(booking_in, current_user)
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/me", response_model=list[BookingRead])
def list_my_bookings(current_user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)
                     ) -> list:
    return BookingRepository(db).list_by_user(current_user.id)


@router.get("", response_model=list[BookingRead], dependencies=[Depends(require_admin)])
def list_bookings(booking_date: date | None = Query(default=None, alias="date"),
                  room_id: int | None = None,
                  user_id: int | None = None,
                  status: str | None = Query(default=None, pattern="^(active|cancelled)$"),
                  db: Session = Depends(get_db)
                  ) -> list:
    return BookingRepository(db).list_filtered(
        booking_date=booking_date,
        room_id=room_id,
        user_id=user_id,
        status=status,
    )


@router.get("/{booking_id}", response_model=BookingRead)
def get_booking(booking_id: int,
                current_user: User = Depends(get_current_user),
                db: Session = Depends(get_db)
                ) -> object:
    service = get_booking_service(db)
    return service.get_booking_for_user(booking_id, current_user)


@router.delete("/{booking_id}", response_model=BookingRead)
def cancel_booking(booking_id: int,
                   current_user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)
                   ) -> object:
    service = get_booking_service(db)
    booking = service.cancel_booking(booking_id, current_user)
    db.commit()
    db.refresh(booking)
    return booking
