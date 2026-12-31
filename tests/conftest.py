import pytest


@pytest.fixture(autouse=True)
def isolate_database_settings(monkeypatch):
    """Keep ordinary tests on temporary SQLite files even if .env uses PostgreSQL."""
    monkeypatch.setenv("DATABASE_URL", "")
