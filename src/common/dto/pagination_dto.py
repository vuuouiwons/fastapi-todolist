import math

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field

from src.common.constant.pagination_constants import DEFAULT_LIMIT
from src.common.constant.pagination_constants import DEFAULT_PAGE
from src.common.constant.pagination_constants import MAX_LIMIT


class PaginationQueryDto(BaseModel):
    """Pagination parameters for paginated list queries."""

    page: int = Field(
        default=DEFAULT_PAGE,
        ge=1,
        description="1-indexed page number to retrieve.",
        examples=[1],
    )
    limit: int = Field(
        default=DEFAULT_LIMIT,
        ge=1,
        le=MAX_LIMIT,
        description="Maximum number of records to return per page.",
        examples=[10],
    )


class PaginationMetadataDto(BaseModel):
    """Pagination metadata returned alongside paginated collections."""

    model_config = ConfigDict(populate_by_name=True)

    page: int = Field(ge=1, description="Current 1-indexed page number.", examples=[1])
    limit: int = Field(ge=1, description="Maximum number of records per page.", examples=[10])
    totalItems: int = Field(ge=0, description="Total number of matching records.", examples=[25])
    totalPages: int = Field(ge=0, description="Total number of available pages.", examples=[3])
    hasNext: bool = Field(description="Whether a next page exists.", examples=[True])
    hasPrev: bool = Field(description="Whether a previous page exists.", examples=[False])

    @classmethod
    def calculate(
        cls,
        page: int,
        limit: int,
        total_items: int,
    ) -> "PaginationMetadataDto":
        """Compute pagination metadata from page, limit, and total item count."""
        total_pages = math.ceil(total_items / limit) if total_items > 0 else 0
        return cls(
            page=page,
            limit=limit,
            totalItems=total_items,
            totalPages=total_pages,
            hasNext=page < total_pages,
            hasPrev=page > 1,
        )


class BulkDeleteRequestDto(BaseModel):
    """Bulk deletion payload containing one or more positive resource identifiers."""

    model_config = ConfigDict(populate_by_name=True)

    ids: list[int] = Field(
        min_length=1,
        description="Non-empty list of positive resource IDs to delete.",
        examples=[[1, 2, 3]],
    )


class BulkDeleteResponseDto(BaseModel):
    """Summary payload returned after a bulk deletion request."""

    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(
        default="Items deleted successfully",
        description="Operation status message.",
        examples=["Items deleted successfully"],
    )
    deletedCount: int = Field(
        ge=0,
        description="Total number of records deleted.",
        examples=[2],
    )
    requestedIDs: list[int] = Field(
        description="List of resource IDs requested for deletion.",
        examples=[[1, 2]],
    )
