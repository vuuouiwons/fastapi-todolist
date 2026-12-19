from sqlalchemy import delete
from sqlalchemy import func
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.modules.resources.todo.entities.todo_entity import TodoEntity


class TodoRepository:
    """Persistence layer for the todo domain."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_id_and_user(
        self,
        todo_id: int,
        user_id: int,
    ) -> TodoEntity | None:
        """Retrieve a single TodoEntity owned by the specified user."""
        statement = select(TodoEntity).where(
            TodoEntity.id == todo_id,
            TodoEntity.user_id == user_id,
        )
        return self.session.scalars(statement).first()

    def find_by_ids_and_user(
        self,
        todo_ids: list[int],
        user_id: int,
    ) -> list[TodoEntity]:
        """Retrieve multiple TodoEntity records matching the provided IDs for a user."""
        if not todo_ids:
            return []
        statement = select(TodoEntity).where(
            TodoEntity.id.in_(todo_ids),
            TodoEntity.user_id == user_id,
        )
        return list(self.session.scalars(statement).all())

    def find_paginated(
        self,
        user_id: int,
        offset: int,
        limit: int,
        search: str | None = None,
        check: bool | None = None,
    ) -> tuple[list[TodoEntity], int]:
        """Retrieve paginated TodoEntity records for a user along with total count."""
        conditions = [TodoEntity.user_id == user_id]
        if search is not None:
            cleaned_search = search.strip()
            if cleaned_search:
                conditions.append(TodoEntity.message.ilike(f"%{cleaned_search}%"))
        if check is not None:
            conditions.append(TodoEntity.check == check)

        total = int(
            self.session.scalar(
                select(func.count(TodoEntity.id)).where(*conditions)
            )
            or 0
        )
        statement = (
            select(TodoEntity)
            .where(*conditions)
            .order_by(TodoEntity.id.asc())
            .offset(offset)
            .limit(limit)
        )
        return list(self.session.scalars(statement).all()), total

    def save(self, todo: TodoEntity) -> TodoEntity:
        """Persist a new or mutated TodoEntity in the active transaction."""
        self.session.add(todo)
        self.session.flush()
        self.session.refresh(todo)
        return todo

    def save_many(self, todos: list[TodoEntity]) -> list[TodoEntity]:
        """Persist multiple TodoEntity records in the active transaction."""
        self.session.add_all(todos)
        self.session.flush()
        for todo in todos:
            self.session.refresh(todo)
        return todos

    def delete(self, todo: TodoEntity) -> None:
        """Delete a single TodoEntity in the active transaction."""
        self.session.delete(todo)
        self.session.flush()

    def delete_by_ids_and_user(
        self,
        todo_ids: list[int],
        user_id: int,
    ) -> int:
        """Delete multiple TodoEntity records owned by the user and return deleted row count."""
        unique_ids = list(dict.fromkeys(todo_ids))
        if not unique_ids:
            return 0
        statement = delete(TodoEntity).where(
            TodoEntity.user_id == user_id,
            TodoEntity.id.in_(unique_ids),
        )
        result = self.session.execute(statement)
        self.session.flush()
        return int(result.rowcount or 0)
