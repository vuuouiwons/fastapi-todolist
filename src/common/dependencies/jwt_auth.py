from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.security import HTTPBearer

from src.common.exceptions.domain_exceptions import EntityNotFoundError
from src.common.exceptions.domain_exceptions import UnauthorizedError
from src.common.utils.security_utils import decode_access_token
from src.modules.resources.auth.auth_module import get_auth_service
from src.modules.resources.auth.auth_service import AuthService
from src.modules.resources.auth.dto.auth_dto import UserResponseDto

http_bearer_security = HTTPBearer(
    scheme_name="BearerAuth",
    description="Enter JWT token obtained from /api/v1/login",
    auto_error=False,
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(http_bearer_security),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponseDto:
    """Validate JWT Bearer credentials and return the authenticated user profile."""
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials
    ):
        raise UnauthorizedError("Unauthorized / Missing or Invalid JWT Token")

    payload = decode_access_token(credentials.credentials)
    subject = payload.get("sub")
    if not subject:
        raise UnauthorizedError("Unauthorized / Missing or Invalid JWT Token")

    try:
        user_id = int(subject)
    except ValueError as exc:
        raise UnauthorizedError("Unauthorized / Missing or Invalid JWT Token") from exc

    try:
        return auth_service.find_by_id(user_id)
    except EntityNotFoundError as exc:
        raise UnauthorizedError("Unauthorized / Missing or Invalid JWT Token") from exc
