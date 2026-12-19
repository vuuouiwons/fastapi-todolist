from sqlalchemy import ForeignKey
from sqlalchemy import String
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from src.common.database.base import AuditTimestampMixin
from src.common.database.base import BIGINT_ID_TYPE
from src.common.database.base import DatabaseBase


class TodolistEntity(AuditTimestampMixin, DatabaseBase):
    """SQLAlchemy ORM entity for the 'todolists' table."""

    __tablename__ = "todolists"

    id: Mapped[int] = mapped_column(
        BIGINT_ID_TYPE,
        primary_key=True,
        autoincrement=True,
        index=True,
    )
    user_id: Mapped[int] = mapped_column(
        BIGINT_ID_TYPE,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
