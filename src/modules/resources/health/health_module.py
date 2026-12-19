from fastapi import APIRouter

from src.modules.resources.health.health_controller import health_router


def get_health_router() -> APIRouter:
    """Expose the health resource router for application registration."""
    return health_router


__all__ = [
    "get_health_router",
]
