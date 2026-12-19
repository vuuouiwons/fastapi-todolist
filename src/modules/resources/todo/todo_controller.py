from collections.abc import Callable

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Path
from fastapi import Query
from fastapi import status

from src.common.constant.pagination_constants import DEFAULT_LIMIT
from src.common.constant.pagination_constants import DEFAULT_PAGE
from src.common.constant.pagination_constants import MAX_LIMIT
from src.common.dependencies.jwt_auth import get_current_user
from src.common.dto.pagination_dto import BulkDeleteRequestDto
from src.common.dto.pagination_dto import BulkDeleteResponseDto
from src.common.dto.pagination_dto import PaginationQueryDto
from src.modules.resources.auth.dto.auth_dto import UserResponseDto
from src.modules.resources.todo.dto.todo_dto import CreateTodoDto
from src.modules.resources.todo.dto.todo_dto import PaginatedTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import SingleDeleteTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import SingleTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import TodoMutationResponseDto
from src.modules.resources.todo.dto.todo_dto import UpdateTodoDto
from src.modules.resources.todo.dto.todo_dto import UpdateTodoEntryDto
from src.modules.resources.todo.todo_service import TodoService
from src.modules.resources.todo.todo_swagger import CREATE_TODO_OPENAPI
from src.modules.resources.todo.todo_swagger import DELETE_TODOS_OPENAPI
from src.modules.resources.todo.todo_swagger import DELETE_TODO_BY_ID_OPENAPI
from src.modules.resources.todo.todo_swagger import GET_TODOS_OPENAPI
from src.modules.resources.todo.todo_swagger import GET_TODO_BY_ID_OPENAPI
from src.modules.resources.todo.todo_swagger import PATCH_TODOS_OPENAPI
from src.modules.resources.todo.todo_swagger import PATCH_TODO_BY_ID_OPENAPI


def create_todo_router(
    todo_service_provider: Callable[..., TodoService],
) -> APIRouter:
    """Create the Todo HTTP transport router bound to the provided TodoService."""
    todo_router = APIRouter(
        prefix="/api/v1/todo",
        tags=["Todo"],
    )

    @todo_router.get("", status_code=status.HTTP_200_OK, **GET_TODOS_OPENAPI)
    def get_todos(
        page: int = Query(
            default=DEFAULT_PAGE,
            ge=1,
            description="Page number (1-based)",
            examples=[1],
        ),
        limit: int = Query(
            default=DEFAULT_LIMIT,
            ge=1,
            le=MAX_LIMIT,
            description="Number of items per page",
            examples=[10],
        ),
        search: str | None = Query(
            default=None,
            description="Filter by message",
            examples=["Buy groceries"],
        ),
        check: bool | None = Query(
            default=None,
            description="Filter by completed check status",
            examples=[False],
        ),
        current_user: UserResponseDto = Depends(get_current_user),
        todo_service: TodoService = Depends(todo_service_provider),
    ) -> PaginatedTodoResponseDto:
        """Retrieve paginated todos for the authenticated user."""
        pagination_query = PaginationQueryDto(page=page, limit=limit)
        return todo_service.find_all_paginated(
            user_id=current_user.id,
            pagination_query=pagination_query,
            search=search,
            check=check,
        )

    @todo_router.post(
        "",
        status_code=status.HTTP_201_CREATED,
        **CREATE_TODO_OPENAPI,
    )
    def create_todo(
        payload: CreateTodoDto | list[CreateTodoDto],
        current_user: UserResponseDto = Depends(get_current_user),
        todo_service: TodoService = Depends(todo_service_provider),
    ) -> TodoMutationResponseDto:
        """Create one or more todos for the authenticated user."""
        return todo_service.create_single_or_bulk(
            user_id=current_user.id,
            payload=payload,
        )

    @todo_router.patch(
        "",
        status_code=status.HTTP_200_OK,
        **PATCH_TODOS_OPENAPI,
    )
    def patch_todos(
        payload: UpdateTodoEntryDto | list[UpdateTodoEntryDto],
        current_user: UserResponseDto = Depends(get_current_user),
        todo_service: TodoService = Depends(todo_service_provider),
    ) -> TodoMutationResponseDto:
        """Update one or more todos by ID for the authenticated user."""
        return todo_service.update_single_or_bulk(
            user_id=current_user.id,
            payload=payload,
        )

    @todo_router.delete(
        "",
        status_code=status.HTTP_200_OK,
        **DELETE_TODOS_OPENAPI,
    )
    def delete_todos(
        payload: BulkDeleteRequestDto,
        current_user: UserResponseDto = Depends(get_current_user),
        todo_service: TodoService = Depends(todo_service_provider),
    ) -> BulkDeleteResponseDto:
        """Bulk delete todos by ID for the authenticated user."""
        return todo_service.delete_bulk(
            user_id=current_user.id,
            todo_ids=payload.ids,
        )

    @todo_router.get(
        "/{id}",
        status_code=status.HTTP_200_OK,
        **GET_TODO_BY_ID_OPENAPI,
    )
    def get_todo_by_id(
        id: int = Path(gt=0, description="Database ID of the todo.", examples=[1]),
        current_user: UserResponseDto = Depends(get_current_user),
        todo_service: TodoService = Depends(todo_service_provider),
    ) -> SingleTodoResponseDto:
        """Retrieve a single todo by ID."""
        return todo_service.find_by_id(todo_id=id, user_id=current_user.id)

    @todo_router.patch(
        "/{id}",
        status_code=status.HTTP_200_OK,
        **PATCH_TODO_BY_ID_OPENAPI,
    )
    def patch_todo_by_id(
        payload: UpdateTodoDto,
        id: int = Path(gt=0, description="Database ID of the todo.", examples=[1]),
        current_user: UserResponseDto = Depends(get_current_user),
        todo_service: TodoService = Depends(todo_service_provider),
    ) -> TodoMutationResponseDto:
        """Update a single todo by ID."""
        return todo_service.update(
            todo_id=id,
            user_id=current_user.id,
            update_dto=payload,
        )

    @todo_router.delete(
        "/{id}",
        status_code=status.HTTP_200_OK,
        **DELETE_TODO_BY_ID_OPENAPI,
    )
    def delete_todo_by_id(
        id: int = Path(gt=0, description="Database ID of the todo.", examples=[1]),
        current_user: UserResponseDto = Depends(get_current_user),
        todo_service: TodoService = Depends(todo_service_provider),
    ) -> SingleDeleteTodoResponseDto:
        """Delete a single todo by ID."""
        return todo_service.delete(todo_id=id, user_id=current_user.id)

    return todo_router
