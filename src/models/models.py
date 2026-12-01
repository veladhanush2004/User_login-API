from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

USERNAME_PATTERN = r"^[A-Za-z0-9_]+$"
HASH_PATTERN = r"^[0-9a-f]{64}$"


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=25, pattern=USERNAME_PATTERN)
    email: EmailStr
    password_hash: str = Field(min_length=64, max_length=64, pattern=HASH_PATTERN)

    @field_validator("username")
    @classmethod
    def lowercase_username(cls, value: str) -> str:
        # "Vela" and "vela" must be the same account.
        return value.lower()


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    identifier: str = Field(min_length=1, max_length=255)  # username or email
    password_hash: str = Field(min_length=64, max_length=64, pattern=HASH_PATTERN)


class RegisterResponse(BaseModel):
    success: bool = True
    message: str = "your credentials have been saved"


class LoginResponse(BaseModel):
    # No token in the body: it travels only in the HttpOnly cookie.
    success: bool = True
    message: str = "user logged in successfully"


class LogoutResponse(BaseModel):
    success: bool = True
    message: str = "logged out successfully"


class UserResponse(BaseModel):
    user_id: int
    username: str
    email: EmailStr
    created_at: datetime | None = None


class MeResponse(BaseModel):
    success: bool = True
    user: UserResponse