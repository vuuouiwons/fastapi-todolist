from typing import TYPE_CHECKING

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field

from src.common.dto.pagination_dto import PaginationMetadataDto
from src.common.utils.datetime_utils import format_iso_datetime

if TYPE_CHECKING:
    from src.modules.resources.todolist.entities.todolist_entity import TodolistEntity


class TodolistResponseDto(BaseModel):
    """Serialized todolist record."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int = Field(description="Database identifier of the todolist.", examples=[1])
    userId: int = Field(description="Owner user database identifier.", examples=[1])
    title: str = Field(description="Title of the todolist.", examples=["Work Tasks"])
    createdAt: str = Field(
        description="ISO 8601 UTC timestamp when the todolist was created.",
        examples=["2026-11-18T03:00:00.000Z"],
    )
    updatedAt: str = Field(
        description="ISO 8601 UTC timestamp when the todolist was last updated.",
        examples=["2026-11-18T03:00:00.000Z"],
    )

    @classmethod
    def from_entity(cls, todolist: "TodolistEntity") -> "TodolistResponseDto":
        """Map a TodolistEntity into a TodolistResponseDto."""
        return cls(
            id=todolist.id,
            userId=todolist.user_id,
            title=todolist.title,
            createdAt=format_iso_datetime(todolist.created_at),
            updatedAt=format_iso_datetime(todolist.updated_at),
        )


class PaginatedTodolistResponseDto(BaseModel):
    """Paginated todolist collection response."""

    model_config = ConfigDict(populate_by_name=True)

    data: list[TodolistResponseDto] = Field(description="Todolists belonging to the current page.")
    pagination: PaginationMetadataDto = Field(description="Pagination metadata.")


class CreateTodolistDto(BaseModel):
    """Input payload for creating or updating a single todolist title."""

    model_config = ConfigDict(populate_by_name=True)

    title: str = Field(
        min_length=1,
        description="Title of the todolist.",
        examples=["Work Tasks"],
    )


class CreateTodolistsWrappedDto(BaseModel):
    """Wrapped bulk creation payload containing a list of todolist inputs."""

    model_config = ConfigDict(populate_by_name=True)

    items: list[CreateTodolistDto] = Field(
        min_length=1,
        description="Non-empty list of todolists to create.",
    )


class UpdateTodolistEntryDto(BaseModel):
    """Input payload for updating a todolist identified by its database ID."""

    model_config = ConfigDict(populate_by_name=True)

    id: int = Field(
        gt=0,
        description="Database identifier of the todolist to update.",
        examples=[1],
    )
    title: str = Field(
        min_length=1,
        description="Updated title of the todolist.",
        examples=["Work Tasks Updated"],
    )


class SingleTodolistResponseDto(BaseModel):
    """Single todolist retrieval response wrapper."""

    model_config = ConfigDict(populate_by_name=True)

    data: TodolistResponseDto = Field(description="Retrieved todolist record.")


class TodolistMutationResponseDto(BaseModel):
    """Response payload returned after creating or updating one or more todolists."""

    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(
        description="Mutation status message.",
        examples=["Todolist(s) created successfully"],
    )
    data: TodolistResponseDto | list[TodolistResponseDto] = Field(
        description="Created or updated todolist record(s).",
    )


class SingleDeleteTodolistResponseDto(BaseModel):
    """Response payload returned after deleting a single todolist by ID."""

    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(
        default="Todolist deleted successfully",
        description="Deletion status message.",
        examples=["Todolist deleted successfully"],
    )
    id: int = Field(description="Database identifier of the deleted todolist.", examples=[1])
