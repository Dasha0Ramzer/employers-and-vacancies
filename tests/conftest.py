import pytest

from src.working_with_database import DBManager


@pytest.fixture
def db_manager() -> "DBManager":
    return DBManager("test", "test")
