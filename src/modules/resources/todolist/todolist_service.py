from src.common.database.base import utc_now
from src.common.dto.pagination_dto import BulkDeleteResponseDto
from src.common.dto.pagination_dto import PaginationMetadataDto
from src.common.dto.pagination_dto import PaginationQueryDto
from src.common.exceptions.domain_exceptions import DomainValidationError
from src.common.exceptions.domain_exceptions import EntityNotFoundError
from src.modules.resources.todolist.dto.todolist_dto import CreateTodolistDto
from src.modules.resources.todolist.dto.todolist_dto import CreateTodolistsWrappedDto
from src.modules.resources.todolist.dto.todolist_dto import PaginatedTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import SingleDeleteTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import SingleTodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import TodolistMutationResponseDto
from src.modules.resources.todolist.dto.todolist_dto import TodolistResponseDto
from src.modules.resources.todolist.dto.todolist_dto import UpdateTodolistEntryDto
from src.modules.resources.todolist.entities.todolist_entity import TodolistEntity
from src.modules.resources.todolist.todolist_repository import TodolistRepository


class TodolistService:
    """Domain service for Todolist CRUD operations (single and bulk)."""

    def __init__(self, todolist_repository: TodolistRepository) -> None:
        self.todolist_repository = todolist_repository

    def find_all_paginated(
        self,
        user_id: int,
        pagination_query: PaginationQueryDto,
        search: str | None = None,
    ) -> PaginatedTodolistResponseDto:
        """Retrieve paginated todolists owned by the user with optional title search."""
        offset = (pagination_query.page - 1) * pagination_query.limit
        entities, total_items = self.todolist_repository.find_paginated(
            user_id=user_id,
            offset=offset,
            limit=pagination_query.limit,
            search=search,
        )
        return PaginatedTodolistResponseDto(
            data=[TodolistResponseDto.from_entity(entity) for entity in entities],
            pagination=PaginationMetadataDto.calculate(
                page=pagination_query.page,
                limit=pagination_query.limit,
                total_items=total_items,
            ),
        )

    def find_by_id(
        self,
        todolist_id: int,
        user_id: int,
    ) -> SingleTodolistResponseDto:
        """Retrieve a single todolist owned by the user by database ID."""
        entity = self.todolist_repository.find_by_id_and_user(todolist_id, user_id)
        if entity is None:
            raise EntityNotFoundError("Resource Not Found")
        return SingleTodolistResponseDto(data=TodolistResponseDto.from_entity(entity))

    def create(
        self,
        user_id: int,
        create_dto: CreateTodolistDto,
    ) -> TodolistMutationResponseDto:
        """Create a single todolist for the user."""
        cleaned_title = create_dto.title.strip()
        if not cleaned_title:
            raise DomainValidationError("Title cannot be empty")
        now = utc_now()
        entity = TodolistEntity(
            user_id=user_id,
            title=cleaned_title,
            created_at=now,
            updated_at=now,
        )
        saved_entity = self.todolist_repository.save(entity)
        return TodolistMutationResponseDto(
            message="Todolist(s) created successfully",
            data=TodolistResponseDto.from_entity(saved_entity),
        )

    def create_bulk(
        self,
        user_id: int,
        create_dtos: list[CreateTodolistDto],
    ) -> TodolistMutationResponseDto:
        """Atomically create multiple todolists for the user."""
        cleaned_titles = [dto.title.strip() for dto in create_dtos if dto.title.strip()]
        if not cleaned_titles:
            raise DomainValidationError("Titles list cannot be empty")
        now = utc_now()
        entities = [
            TodolistEntity(
                user_id=user_id,
                title=title,
                created_at=now,
                updated_at=now,
            )
            for title in cleaned_titles
        ]
        saved_entities = self.todolist_repository.save_many(entities)
        return TodolistMutationResponseDto(
            message="Todolist(s) created successfully",
            data=[TodolistResponseDto.from_entity(entity) for entity in saved_entities],
        )

    def create_single_or_bulk(
        self,
        user_id: int,
        payload: CreateTodolistDto | list[CreateTodolistDto] | CreateTodolistsWrappedDto,
    ) -> TodolistMutationResponseDto:
        """Dispatch single or bulk todolist creation based on the validated payload shape."""
        if isinstance(payload, CreateTodolistDto):
            return self.create(user_id=user_id, create_dto=payload)
        items = payload.items if isinstance(payload, CreateTodolistsWrappedDto) else payload
        return self.create_bulk(user_id=user_id, create_dtos=items)

    def update(
        self,
        todolist_id: int,
        user_id: int,
        update_dto: CreateTodolistDto,
    ) -> TodolistMutationResponseDto:
        """Update a single todolist owned by the user by database ID."""
        cleaned_title = update_dto.title.strip()
        if not cleaned_title:
            raise DomainValidationError("Title cannot be empty")
        entity = self.todolist_repository.find_by_id_and_user(todolist_id, user_id)
        if entity is None:
            raise EntityNotFoundError("Resource Not Found")
        entity.title = cleaned_title
        entity.updated_at = utc_now()
        saved_entity = self.todolist_repository.save(entity)
        return TodolistMutationResponseDto(
            message="Todolist updated successfully",
            data=TodolistResponseDto.from_entity(saved_entity),
        )

    def update_bulk(
        self,
        user_id: int,
        entries: list[UpdateTodolistEntryDto],
    ) -> TodolistMutationResponseDto:
        """Atomically update multiple todolists owned by the user."""
        if not entries:
            raise DomainValidationError("Update items cannot be empty")
        requested_ids = list(dict.fromkeys(entry.id for entry in entries))
        existing_entities = self.todolist_repository.find_by_ids_and_user(
            todolist_ids=requested_ids,
            user_id=user_id,
        )
        entities_by_id = {entity.id: entity for entity in existing_entities}
        if len(entities_by_id) != len(requested_ids):
            raise EntityNotFoundError("Resource Not Found")

        now = utc_now()
        updated_entities: list[TodolistEntity] = []
        for entry in entries:
            cleaned_title = entry.title.strip()
            if not cleaned_title:
                raise DomainValidationError("Title cannot be empty")
            entity = entities_by_id[entry.id]
            entity.title = cleaned_title
            entity.updated_at = now
            updated_entities.append(entity)

        saved_entities = self.todolist_repository.save_many(updated_entities)
        return TodolistMutationResponseDto(
            message="Todolist(s) updated successfully",
            data=[TodolistResponseDto.from_entity(entity) for entity in saved_entities],
        )

    def update_single_or_bulk(
        self,
        user_id: int,
        payload: UpdateTodolistEntryDto | list[UpdateTodolistEntryDto],
    ) -> TodolistMutationResponseDto:
        """Dispatch single or bulk todolist update based on the validated payload shape."""
        if isinstance(payload, UpdateTodolistEntryDto):
            result = self.update(
                todolist_id=payload.id,
                user_id=user_id,
                update_dto=CreateTodolistDto(title=payload.title),
            )
            return TodolistMutationResponseDto(
                message="Todolist(s) updated successfully",
                data=result.data,
            )
        return self.update_bulk(user_id=user_id, entries=payload)

    def delete(
        self,
        todolist_id: int,
        user_id: int,
    ) -> SingleDeleteTodolistResponseDto:
        """Delete a single todolist owned by the user by database ID."""
        entity = self.todolist_repository.find_by_id_and_user(todolist_id, user_id)
        if entity is None:
            raise EntityNotFoundError("Resource Not Found")
        self.todolist_repository.delete(entity)
        return SingleDeleteTodolistResponseDto(
            message="Todolist deleted successfully",
            id=todolist_id,
        )

    def delete_bulk(
        self,
        user_id: int,
        todolist_ids: list[int],
    ) -> BulkDeleteResponseDto:
        """Delete multiple todolists owned by the user by database IDs."""
        deleted_count = self.todolist_repository.delete_by_ids_and_user(
            todolist_ids=todolist_ids,
            user_id=user_id,
        )
        return BulkDeleteResponseDto(
            message="Items deleted successfully",
            deletedCount=deleted_count,
            requestedIDs=todolist_ids,
        )
