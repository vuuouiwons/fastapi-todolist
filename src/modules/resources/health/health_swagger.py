from src.modules.resources.health.dto.health_dto import HealthResponseDto

HEALTHZ_OPENAPI = {
    "summary": "Health check",
    "description": (
        "Returns service liveness status. Excluded from authentication and API version "
        "prefixes."
    ),
    "response_model": HealthResponseDto,
    "responses": {
        200: {
            "description": "Service is healthy and accepting requests.",
            "model": HealthResponseDto,
        }
    },
}
