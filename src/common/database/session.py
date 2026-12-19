from collections.abc import Iterator

from sqlalchemy import Engine
from sqlalchemy import create_engine
from sqlalchemy import event
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.common.config import get_application_settings
from src.common.database.base import DatabaseBase


class DatabaseManager:
    """Manages the SQLAlchemy engine, session factory, and schema initialization."""

    def __init__(self, database_url: str) -> None:
        engine_kwargs: dict[str, object] = {"future": True}
        if database_url.startswith("sqlite"):
            engine_kwargs["connect_args"] = {"check_same_thread": False}
            if ":memory:" in database_url:
                engine_kwargs["poolclass"] = StaticPool

        self.engine: Engine = create_engine(database_url, **engine_kwargs)

        if database_url.startswith("sqlite"):
            @event.listens_for(self.engine, "connect")
            def enable_sqlite_foreign_keys(dbapi_connection, connection_record) -> None:
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()

        self.session_factory: sessionmaker[Session] = sessionmaker(
            bind=self.engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
        )

    def create_tables(self) -> None:
        """Create all registered ORM tables if they do not exist."""
        DatabaseBase.metadata.create_all(bind=self.engine)

    def dispose(self) -> None:
        """Dispose of all pooled engine connections."""
        self.engine.dispose()


database_manager_instance: DatabaseManager | None = None


def get_database_manager() -> DatabaseManager:
    """Return the singleton DatabaseManager initialized from application settings."""
    global database_manager_instance
    if database_manager_instance is None:
        settings = get_application_settings()
        database_manager_instance = DatabaseManager(settings.database_url)
    return database_manager_instance


def set_database_manager(manager: DatabaseManager | None) -> None:
    """Override or reset the global DatabaseManager (used in tests and lifecycle)."""
    global database_manager_instance
    database_manager_instance = manager


def get_db_session() -> Iterator[Session]:
    """Yield a request-scoped SQLAlchemy session with commit/rollback lifecycle."""
    session = get_database_manager().session_factory()
    try:
        yield session
        if session.in_transaction():
            session.commit()
    except Exception:
        if session.in_transaction():
            session.rollback()
        raise
    finally:
        session.close()
