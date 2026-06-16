from fastapi import APIRouter

from app.api.v1 import auth, bookings, rooms, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(rooms.router)
api_router.include_router(bookings.router)
