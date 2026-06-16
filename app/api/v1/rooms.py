from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_admin
from app.models import User
from app.repositories.bookings import BookingRepository
from app.repositories.rooms import RoomRepository
from app.schemas.room import RoomAvailability, RoomCreate, RoomRead, RoomWithSlots
from app.services.availability import AvailabilityService

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("", response_model=list[RoomRead])
def list_rooms(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list:
    return RoomRepository(db).list_active()


@router.post("", response_model=RoomRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
def create_room(room_in: RoomCreate, db: Session = Depends(get_db)) -> object:
    try:
        room = RoomRepository(db).create(
            name=room_in.name,
            capacity=room_in.capacity,
            description=room_in.description,
        )
        db.commit()
        return room
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room with this name already exists",
        ) from exc


@router.get("/availability", response_model=list[RoomAvailability])
def get_rooms_availability(date: date, current_user: User = Depends(get_current_user), 
                           db: Session = Depends(get_db)) -> list[RoomAvailability]:
    service = AvailabilityService(RoomRepository(db), BookingRepository(db))
    return service.get_rooms_availability(date)


@router.get("/{room_id}", response_model=RoomWithSlots)
def get_room(room_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> object:
    room = RoomRepository(db).get_active_with_slots(room_id)
    if room is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )

    return room
