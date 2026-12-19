from collections.abc import Callable

from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from src.modules.resources.auth.auth_service import AuthService
from src.modules.resources.auth.auth_swagger import LOGIN_USER_OPENAPI
from src.modules.resources.auth.auth_swagger import REGISTER_USER_OPENAPI
from src.modules.resources.auth.dto.auth_dto import AuthRequestDto
from src.modules.resources.auth.dto.auth_dto import LoginResponseDto
from src.modules.resources.auth.dto.auth_dto import RegisterResponseDto


def create_auth_router(
    auth_service_provider: Callable[..., AuthService],
) -> APIRouter:
    """Create the Auth HTTP transport router bound to the provided AuthService."""
    auth_router = APIRouter(
        prefix="/api/v1",
        tags=["Auth"],
    )

    @auth_router.post(
        "/register",
        status_code=status.HTTP_201_CREATED,
        **REGISTER_USER_OPENAPI,
    )
    def register_user(
        payload: AuthRequestDto,
        auth_service: AuthService = Depends(auth_service_provider),
    ) -> RegisterResponseDto:
        """Register a new user account."""
        return auth_service.register(payload)

    @auth_router.post(
        "/login",
        status_code=status.HTTP_200_OK,
        **LOGIN_USER_OPENAPI,
    )
    def login_user(
        payload: AuthRequestDto,
        auth_service: AuthService = Depends(auth_service_provider),
    ) -> LoginResponseDto:
        """Authenticate a user and issue a JWT token."""
        return auth_service.login(payload)

    return auth_router
