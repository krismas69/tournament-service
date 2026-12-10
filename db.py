"""Подключение к SQLite. Единая точка для приложения и скриптов."""

import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def get_connection() -> sqlite3.Connection:
    """Создать соединение с базой данных SQLite."""
    db_path = Path(os.getenv("DB_PATH", "instance/tournament.db"))

    if not db_path.is_absolute():
        db_path = Path(__file__).resolve().parent / db_path

    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path, isolation_level="DEFERRED")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
