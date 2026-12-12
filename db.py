"""Подключение к SQLite. Единая точка для приложения и скриптов."""

import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


ALLOWED_ACTIONS = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_INSERT,
    sqlite3.SQLITE_UPDATE,
    sqlite3.SQLITE_DELETE,
    sqlite3.SQLITE_FUNCTION,
    sqlite3.SQLITE_TRANSACTION,
    sqlite3.SQLITE_SAVEPOINT,
    sqlite3.SQLITE_RECURSIVE,
}


def _authorize(action, arg1, arg2, database, source):
    """Разрешить только необходимые SQL-операции."""
    if action in ALLOWED_ACTIONS:
        return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY


def get_connection(*, setup=False) -> sqlite3.Connection:
    """Создать соединение с базой данных SQLite."""
    db_path = Path(os.getenv("DB_PATH", "instance/tournament.db"))

    if not db_path.is_absolute():
        db_path = Path(__file__).resolve().parent / db_path

    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path, isolation_level="DEFERRED")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    if not setup:
        connection.set_authorizer(_authorize)

    return connection
