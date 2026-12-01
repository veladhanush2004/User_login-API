import logging

from fastapi import APIRouter, Cookie, Depends, Response, status
from sqlalchemy.orm import Session

from src.models.models import (
    LoginRequest,
    LoginResponse,
    LogoutResponse,
    MeResponse,
    RegisterRequest,
    RegisterResponse,
)
from src.repositories.database import get_db
from src.repositories.repository import UserRepository
from src.services.service import UserService
from src.settings import settings
from src.utils.custom_exception import NotAuthenticatedException

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/users", tags=["users"])

# Errors are turned into JSON by the global handlers in main.py,
# so the routes do not need their own try/except blocks.


def get_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db))


def get_token(
    token: str | None = Cookie(default=None, alias=settings.cookie_name),
) -> str:
    if not token:
        raise NotAuthenticatedException()
    return token


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(
    data: RegisterRequest,
    service: UserService = Depends(get_service),
) -> RegisterResponse:
    service.register(data)
    return RegisterResponse()


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Login with username or email",
)
def login(
    data: LoginRequest,
    response: Response,
    service: UserService = Depends(get_service),
) -> LoginResponse:
    token = service.login(data)
    response.set_cookie(
        key=settings.cookie_name,
        value=token,
        max_age=settings.access_token_expire_minutes * 60,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/",
    )
    return LoginResponse()


@router.post(
    "/logout",
    response_model=LogoutResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout (clears the auth cookie)",
)
def logout(response: Response) -> LogoutResponse:
    response.delete_cookie(
        key=settings.cookie_name,
        path="/",
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
    )
    return LogoutResponse()


@router.get(
    "/me",
    response_model=MeResponse,
    status_code=status.HTTP_200_OK,
    summary="Get the logged-in user (requires the auth cookie)",
)
def me(
    token: str = Depends(get_token),
    service: UserService = Depends(get_service),
) -> MeResponse:
    return service.get_current_user(token)