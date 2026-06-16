from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import get_settings
from app.repositories.users import UserRepository
from app.schemas.auth import TokenResponse
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def create_token(form_data: OAuth2PasswordRequestForm = Depends(),
                 db: Session = Depends(get_db)
                 ) -> TokenResponse:
    settings = get_settings()
    auth_service = AuthService(UserRepository(db))
    user = auth_service.authenticate_user(
        form_data.username,
        form_data.password,
    )
    access_token = auth_service.create_token_for_user(user)

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
    )
