from fastapi import APIRouter

from src.modules.resources.health.dto.health_dto import HealthResponseDto
from src.modules.resources.health.health_swagger import HEALTHZ_OPENAPI

health_router = APIRouter(tags=["Health"])


@health_router.get("/healthz", **HEALTHZ_OPENAPI)
def get_healthz() -> HealthResponseDto:
    """Return service health status."""
    return HealthResponseDto(status="ok")
