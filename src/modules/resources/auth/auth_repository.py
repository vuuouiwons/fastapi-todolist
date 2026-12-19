from sqlalchemy import select
from sqlalchemy.orm import Session

from src.modules.resources.auth.entities.user_entity import UserEntity


class AuthRepository:
    """Persistence layer for the authentication/user domain."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_id(self, user_id: int) -> UserEntity | None:
        """Retrieve a UserEntity by its primary key."""
        statement = select(UserEntity).where(UserEntity.id == user_id)
        return self.session.scalars(statement).first()

    def find_by_email(self, email: str) -> UserEntity | None:
        """Retrieve a UserEntity by its unique email address."""
        statement = select(UserEntity).where(UserEntity.email == email)
        return self.session.scalars(statement).first()

    def create(self, email: str, password_hash: str) -> UserEntity:
        """Persist a new UserEntity in the active transaction."""
        user = UserEntity(email=email, password_hash=password_hash)
        self.session.add(user)
        self.session.flush()
        self.session.refresh(user)
        return user
