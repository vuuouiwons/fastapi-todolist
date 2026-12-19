from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.common.database.session import get_db_session
from src.modules.resources.todo.todo_controller import create_todo_router
from src.modules.resources.todo.todo_repository import TodoRepository
from src.modules.resources.todo.todo_service import TodoService


def get_todo_repository(
    session: Session = Depends(get_db_session),
) -> TodoRepository:
    """Dependency provider returning a TodoRepository bound to the request session."""
    return TodoRepository(session=session)


def get_todo_service(
    todo_repository: TodoRepository = Depends(get_todo_repository),
) -> TodoService:
    """Dependency provider returning a TodoService."""
    return TodoService(todo_repository=todo_repository)


todo_router = create_todo_router(todo_service_provider=get_todo_service)


def get_todo_router() -> APIRouter:
    """Expose the todo resource router for application registration."""
    return todo_router


__all__ = [
    "get_todo_router",
    "get_todo_service",
]
