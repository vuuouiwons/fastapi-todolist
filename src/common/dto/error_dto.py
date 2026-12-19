from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field


class ErrorResponseDto(BaseModel):
    """Standard error payload returned on HTTP 4xx/5xx responses."""

    model_config = ConfigDict(populate_by_name=True)

    error: str = Field(
        description="Human-readable description of the error.",
        examples=["Error message description"],
    )
