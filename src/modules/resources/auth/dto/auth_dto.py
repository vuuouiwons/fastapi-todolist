from typing import TYPE_CHECKING

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import EmailStr
from pydantic import Field

from src.common.utils.datetime_utils import format_iso_datetime

if TYPE_CHECKING:
    from src.modules.resources.auth.entities.user_entity import UserEntity


class AuthRequestDto(BaseModel):
    """Credentials payload for user registration and login."""

    model_config = ConfigDict(populate_by_name=True)

    email: EmailStr = Field(
        description="User email address.",
        examples=["user@example.com"],
    )
    password: str = Field(
        min_length=6,
        description="User password (minimum 6 characters).",
        examples=["securepassword123"],
    )


class UserResponseDto(BaseModel):
    """Serialized user record exposed by authentication endpoints."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int = Field(description="Database identifier of the user.", examples=[1])
    email: str = Field(description="Registered user email address.", examples=["user@example.com"])
    createdAt: str = Field(
        description="ISO 8601 UTC timestamp when the user was created.",
        examples=["2026-11-18T03:00:00.000Z"],
    )

    @classmethod
    def from_entity(cls, user: "UserEntity") -> "UserResponseDto":
        """Map a UserEntity into a UserResponseDto."""
        return cls(
            id=user.id,
            email=user.email,
            createdAt=format_iso_datetime(user.created_at),
        )


class RegisterResponseDto(BaseModel):
    """Response payload returned after successful user registration."""

    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(
        default="User registered successfully",
        description="Registration status message.",
        examples=["User registered successfully"],
    )
    data: UserResponseDto = Field(description="Newly registered user profile.")


class LoginResponseDto(BaseModel):
    """Response payload returned after successful user authentication."""

    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(
        default="Login successful",
        description="Authentication status message.",
        examples=["Login successful"],
    )
    token: str = Field(
        description="Signed JWT Bearer access token.",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )
    data: UserResponseDto = Field(description="Authenticated user profile.")
