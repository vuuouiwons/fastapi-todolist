from typing import TYPE_CHECKING

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field

from src.common.dto.pagination_dto import PaginationMetadataDto
from src.common.utils.datetime_utils import format_iso_datetime

if TYPE_CHECKING:
    from src.modules.resources.todo.entities.todo_entity import TodoEntity


class TodoResponseDto(BaseModel):
    """Serialized todo item record."""

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int = Field(description="Database identifier of the todo.", examples=[1])
    userId: int = Field(description="Owner user database identifier.", examples=[1])
    message: str = Field(description="Task message text.", examples=["Buy groceries"])
    check: bool = Field(description="Completion status flag.", examples=[False])
    createdAt: str = Field(
        description="ISO 8601 UTC timestamp when the todo was created.",
        examples=["2026-11-18T03:00:00.000Z"],
    )
    updatedAt: str = Field(
        description="ISO 8601 UTC timestamp when the todo was last updated.",
        examples=["2026-11-18T03:00:00.000Z"],
    )

    @classmethod
    def from_entity(cls, todo: "TodoEntity") -> "TodoResponseDto":
        """Map a TodoEntity into a TodoResponseDto."""
        return cls(
            id=todo.id,
            userId=todo.user_id,
            message=todo.message,
            check=todo.check,
            createdAt=format_iso_datetime(todo.created_at),
            updatedAt=format_iso_datetime(todo.updated_at),
        )


class PaginatedTodoResponseDto(BaseModel):
    """Paginated todo collection response."""

    model_config = ConfigDict(populate_by_name=True)

    data: list[TodoResponseDto] = Field(description="Todos belonging to the current page.")
    pagination: PaginationMetadataDto = Field(description="Pagination metadata.")


class CreateTodoDto(BaseModel):
    """Input payload for creating a single todo item."""

    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(
        min_length=1,
        description="Task message text.",
        examples=["Buy groceries"],
    )
    check: bool = Field(
        default=False,
        description="Initial completion status flag.",
        examples=[False],
    )


class UpdateTodoDto(BaseModel):
    """Partial update payload for mutating a single todo item by ID."""

    model_config = ConfigDict(populate_by_name=True)

    message: str | None = Field(
        default=None,
        min_length=1,
        description="Updated task message text.",
        examples=["Updated message"],
    )
    check: bool | None = Field(
        default=None,
        description="Updated completion status flag.",
        examples=[True],
    )


class UpdateTodoEntryDto(UpdateTodoDto):
    """Single todo update targeting a specific database ID in a bulk PATCH."""

    id: int = Field(
        gt=0,
        description="Database identifier of the todo to update.",
        examples=[1],
    )


class SingleTodoResponseDto(BaseModel):
    """Single todo retrieval response wrapper."""

    model_config = ConfigDict(populate_by_name=True)

    data: TodoResponseDto = Field(description="Retrieved todo record.")


class TodoMutationResponseDto(BaseModel):
    """Response payload returned after creating or updating one or more todos."""

    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(
        description="Mutation status message.",
        examples=["Todo(s) created successfully"],
    )
    data: TodoResponseDto | list[TodoResponseDto] = Field(
        description="Created or updated todo record(s).",
    )


class SingleDeleteTodoResponseDto(BaseModel):
    """Response payload returned after deleting a single todo by ID."""

    model_config = ConfigDict(populate_by_name=True)

    message: str = Field(
        default="Todo deleted successfully",
        description="Deletion status message.",
        examples=["Todo deleted successfully"],
    )
    id: int = Field(description="Database identifier of the deleted todo.", examples=[1])
