import logging
from typing import Any
from src.utils.error_codes import ErrorCode
logger = logging.getLogger(__name__)

class AppException(Exception):
    def __init__(self, error_code: ErrorCode, message: str | None = None, details: Any = None):
        self.error_code = error_code
        self.message = message or error_code.message
        self.status_code = error_code.http_status.value
        self.details = details
        super().__init__(self.message)

class UsernameAlreadyExistsException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.USERNAME_ALREADY_EXISTS)


class EmailAlreadyExistsException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.EMAIL_ALREADY_EXISTS)


class InvalidCredentialsException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.INVALID_CREDENTIALS)

class DatabaseException(AppException):
    def __init__(self, details: Any = None):
        super().__init__(ErrorCode.DATABASE_ERROR, details=details)
        
class InternalServerExcepton(AppException):
    def __init__(self, details: Any = None):
        super().__init__(ErrorCode.INTERNAL_SERVER_ERROR, details=details)

class ValidationError(AppException):
    def __init__(self, details: Any = None):
        super().__init__(ErrorCode.VALIDATION_ERROR, details=details)

class UserInactiveException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.USER_INACTIVE)

class TokenExpiredException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.TOKEN_EXPIRED)

class InvalidTokenException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.TOKEN_INVALID)
        
class PasswordTooLongException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.PASSWORD_TOO_LONG)

class InvalidTokenException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.INVALIDTOKEN_TOKENEXCEPTION)
class TokenExpiredException(AppException):
    def __init__(self):
        super().__init__(ErrorCode.TOKEN_EXPIRED_EXCEPTION)