from typing import Any
from unittest.mock import MagicMock, patch

from src.working_with_database import DBManager


def test_init(db_manager: "DBManager") -> None:
    db = db_manager
    assert db.user == "test"


@patch("psycopg2.connect")
def test_connect(mock_connect: Any, db_manager: "DBManager") -> None:
    db = db_manager

    db.connect()

    mock_connect.assert_called_once_with(
        host="localhost",
        database="employers_and_vacancies",
        user="test",
        password="test",
        port="5432",
    )


@patch.object(DBManager, "conn", create=True)
def test_disconnect(mock_conn: Any, db_manager: "DBManager") -> None:
    mock_conn.close = MagicMock()
    db = db_manager
    db.conn = mock_conn

    db.disconnect()

    mock_conn.close.assert_called_once()


@patch("src.working_with_database.DBManager.connect")
@patch("src.working_with_database.DBManager.disconnect")
@patch("src.working_with_database.DBManager.conn")
def test_get_companies_and_vacancies_count(mock_conn: Any, mock_disconnect: Any, mock_connect: Any, db_manager: "DBManager") -> None:
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        ("test_company A", 5),
        ("test_company B", 3),
    ]
    mock_conn.cursor.return_value = mock_cursor

    db = db_manager
    db.conn = mock_conn

    result = db.get_companies_and_vacancies_count()

    assert result == [("test_company A", 5), ("test_company B", 3)]

    mock_conn.cursor.assert_called_once()
    mock_cursor.fetchall.assert_called_once()


@patch("src.working_with_database.DBManager.connect")
@patch("src.working_with_database.DBManager.disconnect")
@patch("src.working_with_database.DBManager.conn")
def test_get_all_vacancies(mock_conn: Any, mock_disconnect: Any, mock_connect: Any, db_manager: "DBManager") -> None:
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        ("test_1", "test_1", 1, 5, "test_1"),
        ("test_2", "test_2", 1, 4, "test_2"),
    ]
    mock_conn.cursor.return_value = mock_cursor

    db = db_manager
    db.conn = mock_conn

    result = db.get_all_vacancies()

    assert result == [("test_1", "test_1", 1, 5, "test_1"), ("test_2", "test_2", 1, 4, "test_2")]

    mock_conn.cursor.assert_called_once()
    mock_cursor.fetchall.assert_called_once()


@patch("src.working_with_database.DBManager.connect")
@patch("src.working_with_database.DBManager.disconnect")
@patch("src.working_with_database.DBManager.conn")
def test_get_avg_salary(mock_conn: Any, mock_disconnect: Any, mock_connect: Any, db_manager: "DBManager") -> None:
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [(10,)]
    mock_conn.cursor.return_value = mock_cursor

    db = db_manager
    db.conn = mock_conn

    result = db.get_avg_salary()

    assert result == [(10,)]

    mock_conn.cursor.assert_called_once()
    mock_cursor.fetchall.assert_called_once()


@patch("src.working_with_database.DBManager.connect")
@patch("src.working_with_database.DBManager.disconnect")
@patch("src.working_with_database.DBManager.conn")
def test_get_vacancies_with_higher_salary(mock_conn: Any, mock_disconnect: Any, mock_connect: Any, db_manager: "DBManager") -> None:
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        ("test_1", "test_1", 1, 5, "test_1"),
        ("test_2", "test_2", 1, 4, "test_2"),
    ]
    mock_conn.cursor.return_value = mock_cursor

    db = db_manager
    db.conn = mock_conn

    result = db.get_vacancies_with_higher_salary()

    assert result == [("test_1", "test_1", 1, 5, "test_1"), ("test_2", "test_2", 1, 4, "test_2")]

    mock_conn.cursor.assert_called_once()
    mock_cursor.fetchall.assert_called_once()


@patch("src.working_with_database.DBManager.connect")
@patch("src.working_with_database.DBManager.disconnect")
@patch("src.working_with_database.DBManager.conn")
def test_get_vacancies_with_keyword(mock_conn: Any, mock_disconnect: Any, mock_connect: Any, db_manager: "DBManager") -> None:
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        ("test_1", "test_1", 1, 5, "test_1"),
        ("test_2", "test_2", 1, 4, "test_2"),
    ]
    mock_conn.cursor.return_value = mock_cursor

    db = db_manager
    db.conn = mock_conn

    result = db.get_vacancies_with_keyword("test")

    assert result == [("test_1", "test_1", 1, 5, "test_1"), ("test_2", "test_2", 1, 4, "test_2")]

    mock_conn.cursor.assert_called_once()
    mock_cursor.fetchall.assert_called_once()
