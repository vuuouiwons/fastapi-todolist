from src.common.dto.error_dto import ErrorResponseDto
from src.common.dto.pagination_dto import BulkDeleteResponseDto
from src.modules.resources.todolist.dto.todolist_dto import PaginatedTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import SingleDeleteTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import SingleTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import TodolistMutationResponseDto

GET_TODOLISTS_OPENAPI = {
    "summary": "Get paginated todolists",
    "description": (
        "Retrieves a paginated list of todolists owned by the authenticated user. "
        "Supports optional case-insensitive title filtering via the 'search' query parameter."
    ),
    "operation_id": "getTodolists",
    "response_model": PaginatedTodolistResponseDto,
    "responses": {
        200: {"model": PaginatedTodolistResponseDto, "description": "Paginated list of todolists"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
    },
}

CREATE_TODOLIST_OPENAPI = {
    "summary": "Create todolist (single or bulk)",
    "description": (
        "Creates a single todolist or bulk-creates multiple todolists (accepts a single object, "
        "an array of objects, or an object wrapping an 'items' array)."
    ),
    "operation_id": "createTodolist",
    "response_model": TodolistMutationResponseDto,
    "responses": {
        201: {"model": TodolistMutationResponseDto, "description": "Todolist(s) created successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
    },
}

PATCH_TODOLISTS_OPENAPI = {
    "summary": "Update todolists in bulk",
    "description": (
        "Updates one or more todolists owned by the authenticated user by their database IDs."
    ),
    "operation_id": "patchTodolists",
    "response_model": TodolistMutationResponseDto,
    "responses": {
        200: {"model": TodolistMutationResponseDto, "description": "Todolist(s) updated successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
        404: {"model": ErrorResponseDto, "description": "Resource Not Found"},
    },
}

DELETE_TODOLISTS_OPENAPI = {
    "summary": "Delete todolists in bulk",
    "description": (
        "Deletes multiple todolists owned by the authenticated user matching the provided IDs."
    ),
    "operation_id": "deleteTodolists",
    "response_model": BulkDeleteResponseDto,
    "responses": {
        200: {"model": BulkDeleteResponseDto, "description": "Todolist(s) deleted successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
    },
}

GET_TODOLIST_BY_ID_OPENAPI = {
    "summary": "Get todolist by ID",
    "description": "Retrieves a single todolist owned by the authenticated user by database ID.",
    "operation_id": "getTodolistByID",
    "response_model": SingleTodolistResponseDto,
    "responses": {
        200: {"model": SingleTodolistResponseDto, "description": "Todolist found"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
        404: {"model": ErrorResponseDto, "description": "Resource Not Found"},
    },
}

PATCH_TODOLIST_BY_ID_OPENAPI = {
    "summary": "Update single todolist by ID",
    "description": "Updates the title of a single todolist owned by the authenticated user.",
    "operation_id": "patchTodolistByID",
    "response_model": TodolistMutationResponseDto,
    "responses": {
        200: {"model": TodolistMutationResponseDto, "description": "Todolist updated successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
        404: {"model": ErrorResponseDto, "description": "Resource Not Found"},
    },
}

DELETE_TODOLIST_BY_ID_OPENAPI = {
    "summary": "Delete single todolist by ID",
    "description": "Deletes a single todolist owned by the authenticated user by database ID.",
    "operation_id": "deleteTodolistByID",
    "response_model": SingleDeleteTodolistResponseDto,
    "responses": {
        200: {"model": SingleDeleteTodolistResponseDto, "description": "Todolist deleted successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
        404: {"model": ErrorResponseDto, "description": "Resource Not Found"},
    },
}
