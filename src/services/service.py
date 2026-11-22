import logging
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from src.repositories.repository import UserRepository
from src.models.models import LoginRequest, RegisterRequest
from src.settings import settings
from src.utils.custom_exception import (
    DatabaseException,
    EmailAlreadyExistsException,
    InvalidCredentialsException,
    PasswordTooLongException,
    UserInactiveException,
    UsernameAlreadyExistsException,
    InvalidTokenException,
    TokenExpiredException
)

logger = logging.getLogger(__name__)

BCRYPT_MAX_BYTES = 72

_DUMMY_HASH = bcrypt.hashpw(b"dummy-password", bcrypt.gensalt()).decode("utf-8")


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository
    def register(self, data: RegisterRequest) -> dict:
        if self._exceeds_bcrypt_limit(data.password):
            raise PasswordTooLongException()

        username = data.username
        email = self._normalize_email(data.email)

        self._ensure_unique(username, email)

        try:
            self.repository.create_user(
                username=username,
                email=email,
                password=self._hash_password(data.password),
            )
        except IntegrityError:
            # Two requests passed the check at the same time; the DB unique
            # constraint caught the loser.
            self.repository.rollback()
            self._ensure_unique(username, email)
            raise DatabaseException()
        except SQLAlchemyError:
            self.repository.rollback()
            logger.exception("failed to create user")
            raise DatabaseException()

        logger.info("user registered: %s", username)
        return {"success": True, "message": "your credentials have been saved"}

    def login(self, data: LoginRequest) -> dict:
        # An over-long password can never match a stored hash. Return the
        # generic error so password rules are not revealed.
        if self._exceeds_bcrypt_limit(data.password):
            raise InvalidCredentialsException()

        identifier = data.identifier.strip()

        try:
            user = self.repository.get_by_username_or_email(
                username=identifier,
                email=self._normalize_email(identifier),
            )
        except SQLAlchemyError:
            logger.exception("failed to fetch user for login")
            raise DatabaseException()

        stored_hash = user.password if user else _DUMMY_HASH
        password_ok = self._verify_password(data.password, stored_hash)

        if not user or not password_ok:
            raise InvalidCredentialsException()
        if not user.is_active:
            raise UserInactiveException()

        return {
            "success": True,
            "message": "user logged in successfully",
            "access_token": self._create_access_token(user),
        }
    def _ensure_unique(self, username: str, email: str) -> None:
        try:
            if self.repository.get_by_username(username):
                raise UsernameAlreadyExistsException()
            if self.repository.get_by_email(email):
                raise EmailAlreadyExistsException()
        except SQLAlchemyError:
            logger.exception("failed to check existing user")
            raise DatabaseException()
        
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
    
    @staticmethod
    def _normalize_email(email: str) -> str:
        return email.strip().lower()

    @staticmethod
    def _exceeds_bcrypt_limit(password: str) -> bool:
        return len(password.encode("utf-8")) > BCRYPT_MAX_BYTES

    @staticmethod
    def _hash_password(password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def _verify_password(plain: str, hashed: str) -> bool:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))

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
            )
        except jwt.ExpiredSignatureError:
            raise TokenExpiredException()
        except jwt.InvalidTokenError:
            raise InvalidTokenException()