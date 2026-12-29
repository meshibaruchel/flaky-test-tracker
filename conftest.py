import pytest


@pytest.fixture(autouse=True)
def use_temporary_database(tmp_path, monkeypatch):
    """Every test gets its own empty database file, deleted afterwards."""
    monkeypatch.setenv("TRACKER_DB", str(tmp_path / "test.db"))