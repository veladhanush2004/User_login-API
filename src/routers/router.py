import logging

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.repositories.database import get_db
from src.repositories.repository import UserRepository
from src.models.models import (
    LoginRequest,
    LoginResponse,
    MeResponse,
    RegisterRequest,
    RegisterResponse,
)
from src.services.service import UserService
from src.utils.custom_exception import AppException, DatabaseException, InvalidTokenException
from src.utils.error_codes import ErrorCode

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/users", tags=["users"])


def get_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db))

bearer_scheme = HTTPBearer(auto_error=False)


def get_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    if credentials is None:
        raise InvalidTokenException()
    return credentials.credentials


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
    try:
        return service.register(data)
    except AppException:
        # Known application errors (duplicate user, password too long, ...)
        raise
    except SQLAlchemyError:
        logger.exception("database error in register")
        raise DatabaseException()
    except Exception:
        logger.exception("unexpected error in register")
        raise AppException(ErrorCode.INTERNAL_SERVER_ERROR)


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Login with username or email",
)
def login(
    data: LoginRequest,
    service: UserService = Depends(get_service),
) -> LoginResponse:
    try:
        return service.login(data)
    except AppException:
        # Known application errors (invalid credentials, inactive user, ...)
        raise
    except SQLAlchemyError:
        logger.exception("database error in login")
        raise DatabaseException()
    except Exception:
        logger.exception("unexpected error in login")
        raise AppException(ErrorCode.INTERNAL_SERVER_ERROR)
@router.get(
    "/me",
    response_model=MeResponse,
    status_code=status.HTTP_200_OK,
    summary="Get the logged-in user (requires Bearer token)",
)

def me(
    token: str = Depends(get_token),
    service: UserService = Depends(get_service),
) -> MeResponse:
    try:
        return service.get_current_user(token)
    except AppException:
        raise
    except SQLAlchemyError:
        logger.exception("database error in me")
        raise DatabaseException()
    except Exception:
        logger.exception("unexpected error in me")
        raise AppException(ErrorCode.INTERNAL_SERVER_ERROR)