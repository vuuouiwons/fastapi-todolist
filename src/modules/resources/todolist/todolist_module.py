from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.common.database.session import get_db_session
from src.modules.resources.todolist.todolist_controller import create_todolist_router
from src.modules.resources.todolist.todolist_repository import TodolistRepository
from src.modules.resources.todolist.todolist_service import TodolistService


def get_todolist_repository(
    session: Session = Depends(get_db_session),
) -> TodolistRepository:
    """Dependency provider returning a TodolistRepository bound to the request session."""
    return TodolistRepository(session=session)


def get_todolist_service(
    todolist_repository: TodolistRepository = Depends(get_todolist_repository),
) -> TodolistService:
    """Dependency provider returning a TodolistService."""
    return TodolistService(todolist_repository=todolist_repository)


todolist_router = create_todolist_router(todolist_service_provider=get_todolist_service)


def get_todolist_router() -> APIRouter:
    """Expose the todolist resource router for application registration."""
    return todolist_router


__all__ = [
    "get_todolist_router",
    "get_todolist_service",
]
