from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.core.security import get_password_hash
from app.models import User
from app.repositories.users import UserRepository
from app.schemas.user import UserCreate


class UserService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def create_user(self, user_in: UserCreate) -> User:
        if self.users.get_by_login(user_in.login) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this login already exists",
            )

        try:
            user = self.users.create(
                login=user_in.login,
                hashed_password=get_password_hash(user_in.password),
                role=user_in.role,
            )
        except IntegrityError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this login already exists",
            ) from exc

        return user
