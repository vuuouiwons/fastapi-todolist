from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.common.config import get_application_settings
from src.common.database.session import DatabaseManager
from src.common.database.session import set_database_manager
from src.main import create_application


@pytest.fixture()
def test_client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[TestClient]:
    """Create an isolated FastAPI TestClient backed by a temporary SQLite database."""
    db_file = tmp_path / "test_todolist.db"
    database_url = f"sqlite:///{db_file.as_posix()}"

    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "test-secret-key-for-pytest-suite-minimum-32-bytes-long",
    )
    get_application_settings.cache_clear()

    manager = DatabaseManager(database_url)
    set_database_manager(manager)

    application = create_application()
    with TestClient(application) as client:
        yield client

    manager.dispose()
    set_database_manager(None)
    get_application_settings.cache_clear()
