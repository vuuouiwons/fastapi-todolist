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
from src.modules.resources.todolist.dto.todolist_dto import CreateTodolistDto
from src.modules.resources.todolist.dto.todolist_dto import CreateTodolistsWrappedDto
from src.modules.resources.todolist.dto.todolist_dto import PaginatedTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import SingleDeleteTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import SingleTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import TodolistMutationResponseDto
from src.modules.resources.todolist.dto.todolist_dto import UpdateTodolistEntryDto
from src.modules.resources.todolist.todolist_service import TodolistService
from src.modules.resources.todolist.todolist_swagger import CREATE_TODOLIST_OPENAPI
from src.modules.resources.todolist.todolist_swagger import DELETE_TODOLISTS_OPENAPI
from src.modules.resources.todolist.todolist_swagger import DELETE_TODOLIST_BY_ID_OPENAPI
from src.modules.resources.todolist.todolist_swagger import GET_TODOLISTS_OPENAPI
from src.modules.resources.todolist.todolist_swagger import GET_TODOLIST_BY_ID_OPENAPI
from src.modules.resources.todolist.todolist_swagger import PATCH_TODOLISTS_OPENAPI
from src.modules.resources.todolist.todolist_swagger import PATCH_TODOLIST_BY_ID_OPENAPI


def create_todolist_router(
    todolist_service_provider: Callable[..., TodolistService],
) -> APIRouter:
    """Create the Todolist HTTP transport router bound to the provided TodolistService."""
    todolist_router = APIRouter(
        prefix="/api/v1/todolist",
        tags=["Todolist"],
    )

    @todolist_router.get("", status_code=status.HTTP_200_OK, **GET_TODOLISTS_OPENAPI)
    def get_todolists(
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
            description="Filter by list title",
            examples=["Work"],
        ),
        current_user: UserResponseDto = Depends(get_current_user),
        todolist_service: TodolistService = Depends(todolist_service_provider),
    ) -> PaginatedTodolistResponseDto:
        """Retrieve paginated todolists for the authenticated user."""
        pagination_query = PaginationQueryDto(page=page, limit=limit)
        return todolist_service.find_all_paginated(
            user_id=current_user.id,
            pagination_query=pagination_query,
            search=search,
        )

    @todolist_router.post(
        "",
        status_code=status.HTTP_201_CREATED,
        **CREATE_TODOLIST_OPENAPI,
    )
    def create_todolist(
        payload: CreateTodolistDto | list[CreateTodolistDto] | CreateTodolistsWrappedDto,
        current_user: UserResponseDto = Depends(get_current_user),
        todolist_service: TodolistService = Depends(todolist_service_provider),
    ) -> TodolistMutationResponseDto:
        """Create one or more todolists for the authenticated user."""
        return todolist_service.create_single_or_bulk(
            user_id=current_user.id,
            payload=payload,
        )

    @todolist_router.patch(
        "",
        status_code=status.HTTP_200_OK,
        **PATCH_TODOLISTS_OPENAPI,
    )
    def patch_todolists(
        payload: UpdateTodolistEntryDto | list[UpdateTodolistEntryDto],
        current_user: UserResponseDto = Depends(get_current_user),
        todolist_service: TodolistService = Depends(todolist_service_provider),
    ) -> TodolistMutationResponseDto:
        """Update one or more todolists by ID for the authenticated user."""
        return todolist_service.update_single_or_bulk(
            user_id=current_user.id,
            payload=payload,
        )

    @todolist_router.delete(
        "",
        status_code=status.HTTP_200_OK,
        **DELETE_TODOLISTS_OPENAPI,
    )
    def delete_todolists(
        payload: BulkDeleteRequestDto,
        current_user: UserResponseDto = Depends(get_current_user),
        todolist_service: TodolistService = Depends(todolist_service_provider),
    ) -> BulkDeleteResponseDto:
        """Bulk delete todolists by ID for the authenticated user."""
        return todolist_service.delete_bulk(
            user_id=current_user.id,
            todolist_ids=payload.ids,
        )

    @todolist_router.get(
        "/{id}",
        status_code=status.HTTP_200_OK,
        **GET_TODOLIST_BY_ID_OPENAPI,
    )
    def get_todolist_by_id(
        id: int = Path(gt=0, description="Database ID of the todolist.", examples=[1]),
        current_user: UserResponseDto = Depends(get_current_user),
        todolist_service: TodolistService = Depends(todolist_service_provider),
    ) -> SingleTodolistResponseDto:
        """Retrieve a single todolist by ID."""
        return todolist_service.find_by_id(todolist_id=id, user_id=current_user.id)

    @todolist_router.patch(
        "/{id}",
        status_code=status.HTTP_200_OK,
        **PATCH_TODOLIST_BY_ID_OPENAPI,
    )
    def patch_todolist_by_id(
        payload: CreateTodolistDto,
        id: int = Path(gt=0, description="Database ID of the todolist.", examples=[1]),
        current_user: UserResponseDto = Depends(get_current_user),
        todolist_service: TodolistService = Depends(todolist_service_provider),
    ) -> TodolistMutationResponseDto:
        """Update a single todolist by ID."""
        return todolist_service.update(
            todolist_id=id,
            user_id=current_user.id,
            update_dto=payload,
        )

    @todolist_router.delete(
        "/{id}",
        status_code=status.HTTP_200_OK,
        **DELETE_TODOLIST_BY_ID_OPENAPI,
    )
    def delete_todolist_by_id(
        id: int = Path(gt=0, description="Database ID of the todolist.", examples=[1]),
        current_user: UserResponseDto = Depends(get_current_user),
        todolist_service: TodolistService = Depends(todolist_service_provider),
    ) -> SingleDeleteTodolistResponseDto:
        """Delete a single todolist by ID."""
        return todolist_service.delete(todolist_id=id, user_id=current_user.id)

    return todolist_router
