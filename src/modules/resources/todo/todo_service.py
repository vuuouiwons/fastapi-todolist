from src.common.database.base import utc_now
from src.common.dto.pagination_dto import BulkDeleteResponseDto
from src.common.dto.pagination_dto import PaginationMetadataDto
from src.common.dto.pagination_dto import PaginationQueryDto
from src.common.exceptions.domain_exceptions import DomainValidationError
from src.common.exceptions.domain_exceptions import EntityNotFoundError
from src.modules.resources.todo.dto.todo_dto import CreateTodoDto
from src.modules.resources.todo.dto.todo_dto import PaginatedTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import SingleDeleteTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import SingleTodoResponseDto
from src.modules.resources.todo.dto.todo_dto import TodoMutationResponseDto
from src.modules.resources.todo.dto.todo_dto import TodoResponseDto
from src.modules.resources.todo.dto.todo_dto import UpdateTodoDto
from src.modules.resources.todo.dto.todo_dto import UpdateTodoEntryDto
from src.modules.resources.todo.entities.todo_entity import TodoEntity
from src.modules.resources.todo.todo_repository import TodoRepository


class TodoService:
    """Domain service for Todo CRUD operations (single and bulk)."""

    def __init__(self, todo_repository: TodoRepository) -> None:
        self.todo_repository = todo_repository

    def find_all_paginated(
        self,
        user_id: int,
        pagination_query: PaginationQueryDto,
        search: str | None = None,
        check: bool | None = None,
    ) -> PaginatedTodoResponseDto:
        """Retrieve paginated todos owned by the user with optional search and check filter."""
        offset = (pagination_query.page - 1) * pagination_query.limit
        entities, total_items = self.todo_repository.find_paginated(
            user_id=user_id,
            offset=offset,
            limit=pagination_query.limit,
            search=search,
            check=check,
        )
        return PaginatedTodoResponseDto(
            data=[TodoResponseDto.from_entity(entity) for entity in entities],
            pagination=PaginationMetadataDto.calculate(
                page=pagination_query.page,
                limit=pagination_query.limit,
                total_items=total_items,
            ),
        )

    def find_by_id(
        self,
        todo_id: int,
        user_id: int,
    ) -> SingleTodoResponseDto:
        """Retrieve a single todo owned by the user by database ID."""
        entity = self.todo_repository.find_by_id_and_user(todo_id, user_id)
        if entity is None:
            raise EntityNotFoundError("Resource Not Found")
        return SingleTodoResponseDto(data=TodoResponseDto.from_entity(entity))

    def create(
        self,
        user_id: int,
        create_dto: CreateTodoDto,
    ) -> TodoMutationResponseDto:
        """Create a single todo for the user."""
        cleaned_message = create_dto.message.strip()
        if not cleaned_message:
            raise DomainValidationError("Message cannot be empty")
        now = utc_now()
        entity = TodoEntity(
            user_id=user_id,
            message=cleaned_message,
            check=create_dto.check,
            created_at=now,
            updated_at=now,
        )
        saved_entity = self.todo_repository.save(entity)
        return TodoMutationResponseDto(
            message="Todo(s) created successfully",
            data=TodoResponseDto.from_entity(saved_entity),
        )

    def create_bulk(
        self,
        user_id: int,
        create_dtos: list[CreateTodoDto],
    ) -> TodoMutationResponseDto:
        """Atomically create multiple todos for the user."""
        if not create_dtos:
            raise DomainValidationError("Items list cannot be empty")
        now = utc_now()
        entities: list[TodoEntity] = []
        for dto in create_dtos:
            cleaned_message = dto.message.strip()
            if cleaned_message:
                entities.append(
                    TodoEntity(
                        user_id=user_id,
                        message=cleaned_message,
                        check=dto.check,
                        created_at=now,
                        updated_at=now,
                    )
                )
        if not entities:
            raise DomainValidationError("No valid items provided")
        saved_entities = self.todo_repository.save_many(entities)
        return TodoMutationResponseDto(
            message="Todo(s) created successfully",
            data=[TodoResponseDto.from_entity(entity) for entity in saved_entities],
        )

    def create_single_or_bulk(
        self,
        user_id: int,
        payload: CreateTodoDto | list[CreateTodoDto],
    ) -> TodoMutationResponseDto:
        """Dispatch single or bulk todo creation based on the validated payload shape."""
        if isinstance(payload, CreateTodoDto):
            return self.create(user_id=user_id, create_dto=payload)
        return self.create_bulk(user_id=user_id, create_dtos=payload)

    def update(
        self,
        todo_id: int,
        user_id: int,
        update_dto: UpdateTodoDto,
    ) -> TodoMutationResponseDto:
        """Update a single todo owned by the user by database ID."""
        entity = self.todo_repository.find_by_id_and_user(todo_id, user_id)
        if entity is None:
            raise EntityNotFoundError("Resource Not Found")
        self._apply_update(entity, update_dto, utc_now())
        saved_entity = self.todo_repository.save(entity)
        return TodoMutationResponseDto(
            message="Todo updated successfully",
            data=TodoResponseDto.from_entity(saved_entity),
        )

    def update_bulk(
        self,
        user_id: int,
        entries: list[UpdateTodoEntryDto],
    ) -> TodoMutationResponseDto:
        """Atomically update multiple todos owned by the user."""
        if not entries:
            raise DomainValidationError("Update items cannot be empty")
        requested_ids = list(dict.fromkeys(entry.id for entry in entries))
        existing_entities = self.todo_repository.find_by_ids_and_user(
            todo_ids=requested_ids,
            user_id=user_id,
        )
        entities_by_id = {entity.id: entity for entity in existing_entities}
        if len(entities_by_id) != len(requested_ids):
            raise EntityNotFoundError("Resource Not Found")

        now = utc_now()
        updated_entities: list[TodoEntity] = []
        for entry in entries:
            entity = entities_by_id[entry.id]
            self._apply_update(entity, entry, now)
            updated_entities.append(entity)

        saved_entities = self.todo_repository.save_many(updated_entities)
        return TodoMutationResponseDto(
            message="Todo(s) updated successfully",
            data=[TodoResponseDto.from_entity(entity) for entity in saved_entities],
        )

    def update_single_or_bulk(
        self,
        user_id: int,
        payload: UpdateTodoEntryDto | list[UpdateTodoEntryDto],
    ) -> TodoMutationResponseDto:
        """Dispatch single or bulk todo update based on the validated payload shape."""
        if isinstance(payload, UpdateTodoEntryDto):
            result = self.update(
                todo_id=payload.id,
                user_id=user_id,
                update_dto=UpdateTodoDto(message=payload.message, check=payload.check),
            )
            return TodoMutationResponseDto(
                message="Todo(s) updated successfully",
                data=result.data,
            )
        return self.update_bulk(user_id=user_id, entries=payload)

    def delete(
        self,
        todo_id: int,
        user_id: int,
    ) -> SingleDeleteTodoResponseDto:
        """Delete a single todo owned by the user by database ID."""
        entity = self.todo_repository.find_by_id_and_user(todo_id, user_id)
        if entity is None:
            raise EntityNotFoundError("Resource Not Found")
        self.todo_repository.delete(entity)
        return SingleDeleteTodoResponseDto(
            message="Todo deleted successfully",
            id=todo_id,
        )

    def delete_bulk(
        self,
        user_id: int,
        todo_ids: list[int],
    ) -> BulkDeleteResponseDto:
        """Delete multiple todos owned by the user by database IDs."""
        deleted_count = self.todo_repository.delete_by_ids_and_user(
            todo_ids=todo_ids,
            user_id=user_id,
        )
        return BulkDeleteResponseDto(
            message="Items deleted successfully",
            deletedCount=deleted_count,
            requestedIDs=todo_ids,
        )

    def _apply_update(
        self,
        entity: TodoEntity,
        update_dto: UpdateTodoDto,
        timestamp,
    ) -> None:
        if update_dto.message is not None:
            cleaned_message = update_dto.message.strip()
            if not cleaned_message:
                raise DomainValidationError("Message cannot be empty")
            entity.message = cleaned_message
        if update_dto.check is not None:
            entity.check = update_dto.check
        entity.updated_at = timestamp
