import logging
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from src.models.models import LoginRequest, RegisterRequest
from src.repositories.repository import UserRepository
from src.settings import settings
from src.utils.custom_exception import (
    DatabaseException,
    EmailAlreadyExistsException,
    InvalidCredentialsException,
    InvalidTokenException,
    TokenExpiredException,
    UserInactiveException,
    UsernameAlreadyExistsException,
)

logger = logging.getLogger(__name__)

# Used when the user does not exist, so "unknown user" and "wrong password"
# take about the same time and cannot be told apart by timing.
_DUMMY_HASH = bcrypt.hashpw(b"dummy-password", bcrypt.gensalt()).decode("utf-8")


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    # ---------- register ----------
    def register(self, data: RegisterRequest) -> None:
        username = data.username  # already lower-cased by the model
        email = self._normalize_email(data.email)

        self._ensure_unique(username, email)

        try:
            self.repository.create_user(
                username=username,
                email=email,
                hashed_password=self._hash_password(data.password_hash),
            )
        except IntegrityError:
            # Two requests passed the check at the same time; the DB unique
            # constraint caught the loser. Re-check to give a precise 409.
            self.repository.rollback()
            self._ensure_unique(username, email)
            raise DatabaseException()
        except SQLAlchemyError:
            self.repository.rollback()
            logger.exception("failed to create user")
            raise DatabaseException()

        logger.info("user registered: %s", username)

    # ---------- login ----------
    def login(self, data: LoginRequest) -> str:
        """Return a JWT access token. Raises AppException on any failure."""
        identifier = data.identifier.strip().lower()

        try:
            user = self.repository.get_by_username_or_email(
                username=identifier,
                email=self._normalize_email(identifier),
            )
        except SQLAlchemyError:
            logger.exception("failed to fetch user for login")
            raise DatabaseException()

        stored_hash = user.password if user else _DUMMY_HASH
        password_ok = self._verify_password(data.password_hash, stored_hash)

        if not user or not password_ok:
            raise InvalidCredentialsException()
        if not user.is_active:
            raise UserInactiveException()

        return self._create_access_token(user)

    # ---------- current user ----------
    def get_current_user(self, token: str) -> dict:
        payload = self._decode_token(token)

        user_id = payload.get("sub")
        if not user_id or not str(user_id).isdigit():
            raise InvalidTokenException()

        try:
            user = self.repository.get_by_id(int(user_id))
        except SQLAlchemyError:
            logger.exception("failed to fetch user for token")
            raise DatabaseException()

        if not user:
            raise InvalidTokenException()
        if not user.is_active:
            raise UserInactiveException()

        return {
            "success": True,
            "user": {
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
                "created_at": user.created_at,
            },
        }

    # ---------- helpers ----------
    def _ensure_unique(self, username: str, email: str) -> None:
        try:
            if self.repository.get_by_username(username):
                raise UsernameAlreadyExistsException()
            if self.repository.get_by_email(email):
                raise EmailAlreadyExistsException()
        except SQLAlchemyError:
            logger.exception("failed to check existing user")
            raise DatabaseException()

    @staticmethod
    def _normalize_email(email: str) -> str:
        return email.strip().lower()

    @staticmethod
    def _hash_password(client_hash: str) -> str:
        # client_hash is the 64-char PBKDF2 output from the browser (64 bytes,
        # under bcrypt's 72-byte limit). bcrypt adds its own random salt.
        return bcrypt.hashpw(client_hash.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def _verify_password(client_hash: str, stored_hash: str) -> bool:
        return bcrypt.checkpw(client_hash.encode("utf-8"), stored_hash.encode("utf-8"))

    @staticmethod
    def _create_access_token(user) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user.user_id),
            "username": user.username,
            "iat": now,
            "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    @staticmethod
    def _decode_token(token: str) -> dict:
        try:
            return jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=[settings.jwt_algorithm],
                options={"require": ["exp", "sub"]},
            )
        except jwt.ExpiredSignatureError:
            raise TokenExpiredException()
        except jwt.InvalidTokenError:
            raise InvalidTokenException()