from fastapi import HTTPException, status

from app.core.security import create_access_token, verify_password
from app.models import User
from app.repositories.users import UserRepository


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def authenticate_user(self, login: str, password: str) -> User:
        user = self.users.get_by_login(login)
        if user is None or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid login or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is inactive",
            )

        return user

    def create_token_for_user(self, user: User) -> str:
        return create_access_token(subject=str(user.id))
