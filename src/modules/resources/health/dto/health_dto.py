from pydantic import BaseModel
from pydantic import Field


class HealthResponseDto(BaseModel):
    """Liveness response payload returned by GET /healthz."""

    status: str = Field(
        default="ok",
        description="Current service liveness status.",
        examples=["ok"],
    )
