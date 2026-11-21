import logging

from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.repositories.database import get_db
from src.repositories.repository import UserRepository
from src.models.models import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
)
from src.services.service import UserService
from src.utils.custom_exception import AppException, DatabaseException
from src.utils.error_codes import ErrorCode

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/users", tags=["users"])


def get_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db))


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