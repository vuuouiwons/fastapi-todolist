from src.common.dto.error_dto import ErrorResponseDto
from src.common.dto.pagination_dto import BulkDeleteResponseDto
from src.modules.resources.todo.dto.todo_dto import PaginatedTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import SingleDeleteTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import SingleTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import TodoMutationResponseDto

GET_TODOS_OPENAPI = {
    "summary": "Get paginated todos",
    "description": (
        "Retrieves a paginated list of todos owned by the authenticated user. "
        "Supports optional case-insensitive message search and completion check filtering."
    ),
    "operation_id": "getTodos",
    "response_model": PaginatedTodoResponseDto,
    "responses": {
        200: {"model": PaginatedTodoResponseDto, "description": "Paginated list of todos"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
    },
}

CREATE_TODO_OPENAPI = {
    "summary": "Create todo (single or bulk)",
    "description": (
        "Creates a single todo or bulk-creates multiple todos for the authenticated user."
    ),
    "operation_id": "createTodo",
    "response_model": TodoMutationResponseDto,
    "responses": {
        201: {"model": TodoMutationResponseDto, "description": "Todo(s) created successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
    },
}

PATCH_TODOS_OPENAPI = {
    "summary": "Update todos in bulk",
    "description": (
        "Updates one or more todos owned by the authenticated user by their database IDs."
    ),
    "operation_id": "patchTodos",
    "response_model": TodoMutationResponseDto,
    "responses": {
        200: {"model": TodoMutationResponseDto, "description": "Todo(s) updated successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
        404: {"model": ErrorResponseDto, "description": "Resource Not Found"},
    },
}

DELETE_TODOS_OPENAPI = {
    "summary": "Delete todos in bulk",
    "description": (
        "Deletes multiple todos owned by the authenticated user matching the provided IDs."
    ),
    "operation_id": "deleteTodos",
    "response_model": BulkDeleteResponseDto,
    "responses": {
        200: {"model": BulkDeleteResponseDto, "description": "Todo(s) deleted successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
    },
}

GET_TODO_BY_ID_OPENAPI = {
    "summary": "Get todo by ID",
    "description": "Retrieves a single todo owned by the authenticated user by database ID.",
    "operation_id": "getTodoByID",
    "response_model": SingleTodoResponseDto,
    "responses": {
        200: {"model": SingleTodoResponseDto, "description": "Todo found"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
        404: {"model": ErrorResponseDto, "description": "Resource Not Found"},
    },
}

PATCH_TODO_BY_ID_OPENAPI = {
    "summary": "Update single todo by ID",
    "description": "Updates message and/or check status of a single todo owned by the authenticated user.",
    "operation_id": "patchTodoByID",
    "response_model": TodoMutationResponseDto,
    "responses": {
        200: {"model": TodoMutationResponseDto, "description": "Todo updated successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
        404: {"model": ErrorResponseDto, "description": "Resource Not Found"},
    },
}

DELETE_TODO_BY_ID_OPENAPI = {
    "summary": "Delete single todo by ID",
    "description": "Deletes a single todo owned by the authenticated user by database ID.",
    "operation_id": "deleteTodoByID",
    "response_model": SingleDeleteTodoResponseDto,
    "responses": {
        200: {"model": SingleDeleteTodoResponseDto, "description": "Todo deleted successfully"},
        400: {"model": ErrorResponseDto, "description": "Bad Request / Validation Failure"},
        401: {"model": ErrorResponseDto, "description": "Unauthorized / Missing or Invalid JWT Token"},
        404: {"model": ErrorResponseDto, "description": "Resource Not Found"},
    },
}
