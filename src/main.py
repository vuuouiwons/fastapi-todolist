from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.common.database.session import get_database_manager
from src.common.exceptions.domain_exceptions import register_exception_handlers
from src.modules.resources.auth.auth_module import get_auth_router
from src.modules.resources.auth.entities.user_entity import UserEntity
from src.modules.resources.health.health_module import get_health_router
from src.modules.resources.todo.entities.todo_entity import TodoEntity
from src.modules.resources.todo.todo_module import get_todo_router
from src.modules.resources.todolist.entities.todolist_entity import TodolistEntity
from src.modules.resources.todolist.todolist_module import get_todolist_router

REGISTERED_ENTITIES = (
    UserEntity,
    TodolistEntity,
    TodoEntity,
)


@asynccontextmanager
async def application_lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize database tables on startup and dispose connections on shutdown."""
    database_manager = get_database_manager()
    database_manager.create_tables()
    yield
    database_manager.dispose()


def create_application() -> FastAPI:
    """Create and configure the FastAPI Todolist application."""
    application = FastAPI(
        title="FastAPI Todolist API",
        description=(
            "Modular NestJS-style FastAPI RESTful API (Module -> Controller -> Service -> Repository) "
            "for Todo and Todolist management backed by SQLAlchemy ORM."
        ),
        version="1.0.0",
        lifespan=application_lifespan,
        servers=[
            {"url": "http://localhost:8080", "description": "Local Development Server"}
        ],
    )

    register_exception_handlers(application)
    application.include_router(get_health_router())
    application.include_router(get_auth_router())
    application.include_router(get_todolist_router())
    application.include_router(get_todo_router())

    return application


app = create_application()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.main:app", host="0.0.0.0", port=8080, reload=True)
