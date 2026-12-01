import logging
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_PATH, env_file_encoding="utf-8", extra="ignore"
    )

    db_host: str
    db_port: int
    db_username: str
    db_name: str
    db_password: str

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Cookie that carries the JWT. HttpOnly means JavaScript can never read it.
    cookie_name: str = "access_token"
    cookie_secure: bool = False  # set COOKIE_SECURE=true when served over HTTPS
    cookie_samesite: Literal["lax", "strict", "none"] = "lax"


settings = Settings()
logger.info("settings loaded successfully")