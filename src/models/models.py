from pydantic import BaseModel, EmailStr, Field

USERNAME_PATTERN = r"^[A-Za-z0-9_]+$"


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=25, pattern=USERNAME_PATTERN)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=1, max_length=255)  # username or email
    password: str = Field(min_length=1, max_length=72)


class RegisterResponse(BaseModel):
    success: bool = True
    message: str = "your credentials have been saved"


class LoginResponse(BaseModel):
    success: bool = True
    message: str = "user logged in successfully"
    access_token: str
    token_type: str = "bearer"