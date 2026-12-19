from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.common.database.session import get_db_session
from src.modules.resources.auth.auth_controller import create_auth_router
from src.modules.resources.auth.auth_repository import AuthRepository
from src.modules.resources.auth.auth_service import AuthService


def get_auth_repository(
    session: Session = Depends(get_db_session),
) -> AuthRepository:
    """Dependency provider returning an AuthRepository bound to the request session."""
    return AuthRepository(session=session)


def get_auth_service(
    auth_repository: AuthRepository = Depends(get_auth_repository),
) -> AuthService:
    """Dependency provider returning an AuthService."""
    return AuthService(auth_repository=auth_repository)


auth_router = create_auth_router(auth_service_provider=get_auth_service)


def get_auth_router() -> APIRouter:
    """Expose the auth resource router for application registration."""
    return auth_router


__all__ = [
    "get_auth_router",
    "get_auth_service",
]
