from sqlalchemy import delete
from sqlalchemy import func
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.modules.resources.todolist.entities.todolist_entity import TodolistEntity


class TodolistRepository:
    """Persistence layer for the todolist domain."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_id_and_user(
        self,
        todolist_id: int,
        user_id: int,
    ) -> TodolistEntity | None:
        """Retrieve a single TodolistEntity owned by the specified user."""
        statement = select(TodolistEntity).where(
            TodolistEntity.id == todolist_id,
            TodolistEntity.user_id == user_id,
        )
        return self.session.scalars(statement).first()

    def find_by_ids_and_user(
        self,
        todolist_ids: list[int],
        user_id: int,
    ) -> list[TodolistEntity]:
        """Retrieve multiple TodolistEntity records matching the provided IDs for a user."""
        if not todolist_ids:
            return []
        statement = select(TodolistEntity).where(
            TodolistEntity.id.in_(todolist_ids),
            TodolistEntity.user_id == user_id,
        )
        return list(self.session.scalars(statement).all())

    def find_paginated(
        self,
        user_id: int,
        offset: int,
        limit: int,
        search: str | None = None,
    ) -> tuple[list[TodolistEntity], int]:
        """Retrieve paginated TodolistEntity records for a user along with total count."""
        conditions = [TodolistEntity.user_id == user_id]
        if search is not None:
            cleaned_search = search.strip()
            if cleaned_search:
                conditions.append(TodolistEntity.title.ilike(f"%{cleaned_search}%"))

        total = int(
            self.session.scalar(
                select(func.count(TodolistEntity.id)).where(*conditions)
            )
            or 0
        )
        statement = (
            select(TodolistEntity)
            .where(*conditions)
            .order_by(TodolistEntity.id.asc())
            .offset(offset)
            .limit(limit)
        )
        return list(self.session.scalars(statement).all()), total

    def save(self, todolist: TodolistEntity) -> TodolistEntity:
        """Persist a new or mutated TodolistEntity in the active transaction."""
        self.session.add(todolist)
        self.session.flush()
        self.session.refresh(todolist)
        return todolist

    def save_many(self, todolists: list[TodolistEntity]) -> list[TodolistEntity]:
        """Persist multiple TodolistEntity records in the active transaction."""
        self.session.add_all(todolists)
        self.session.flush()
        for todolist in todolists:
            self.session.refresh(todolist)
        return todolists

    def delete(self, todolist: TodolistEntity) -> None:
        """Delete a single TodolistEntity in the active transaction."""
        self.session.delete(todolist)
        self.session.flush()

    def delete_by_ids_and_user(
        self,
        todolist_ids: list[int],
        user_id: int,
    ) -> int:
        """Delete multiple TodolistEntity records owned by the user and return deleted row count."""
        unique_ids = list(dict.fromkeys(todolist_ids))
        if not unique_ids:
            return 0
        statement = delete(TodolistEntity).where(
            TodolistEntity.user_id == user_id,
            TodolistEntity.id.in_(unique_ids),
        )
        result = self.session.execute(statement)
        self.session.flush()
        return int(result.rowcount or 0)
