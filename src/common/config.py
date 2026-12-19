from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class ApplicationSettings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    jwt_secret_key: str = Field(
        default="super-secret-key-fastapi-todolist-2026",
        description="Secret key used to sign and verify JWT access tokens.",
    )
    jwt_algorithm: str = Field(
        default="HS256",
        description="Cryptographic signing algorithm for JWT tokens.",
    )
    access_token_expire_minutes: int = Field(
        default=60 * 24,
        ge=1,
        description="Lifetime of issued JWT access tokens in minutes.",
    )
    database_url: str = Field(
        default="sqlite:///./todolist.db",
        description="SQLAlchemy database connection URL.",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_application_settings() -> ApplicationSettings:
    """Return cached application settings loaded from environment variables."""
    return ApplicationSettings()
