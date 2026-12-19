from datetime import datetime

from sqlalchemy import DateTime
from sqlalchemy import String
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from src.common.database.base import BIGINT_ID_TYPE
from src.common.database.base import DatabaseBase
from src.common.database.base import utc_now


class UserEntity(DatabaseBase):
    """SQLAlchemy ORM entity for the 'users' table."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        BIGINT_ID_TYPE,
        primary_key=True,
        autoincrement=True,
        index=True,
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
