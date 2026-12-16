"""Конфигурация pytest и общие фикстуры."""

from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Создаёт тестовую БД, применяет схему и заполняет seed."""
    with TemporaryDirectory() as folder:
        db_path = Path(folder) / "tournament_test.db"

        with pytest.MonkeyPatch.context() as mp:
            mp.setenv("DB_PATH", str(db_path))

            from db import get_connection
            from seed import seed

            schema_path = Path(__file__).resolve().parents[1] / "schema.sql"

            conn = get_connection(setup=True)
            try:
                conn.executescript(schema_path.read_text(encoding="utf-8"))
                conn.commit()
            finally:
                conn.close()

            seed()

            yield db_path


@pytest.fixture
def client(setup_test_database):
    """Flask test client — эмуляция HTTP без сети."""
    from app import create_app

    app = create_app("test")
    app.config["DB_PATH"] = str(setup_test_database)

    with app.test_client() as c:
        yield c


@pytest.fixture(scope="session")
def games_map(setup_test_database):
    """Название игры и её ID."""
    from db import get_connection

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM games")
        return {row["name"]: row["id"] for row in cursor.fetchall()}
    finally:
        conn.close()


@pytest.fixture
def many_tournaments(setup_test_database):
    """Добавляет 10 турниров на время теста. Удаляет после.

    Нужно для проверки пагинации (6 на страницу).
    """
    from db import get_connection

    conn = get_connection()
    inserted_ids: list[int] = []

    try:
        cur = conn.cursor()

        # game_id = 1 (Dota 2), organizer_id = 2 (organizer1 из seed)
        for i in range(10):
            cur.execute(
                "INSERT INTO tournaments "
                "(title, description, game_id, organizer_id, format, "
                " registration_type, status, max_participants, "
                " start_date, end_date) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    f"TEST-PAGINATION-{i:02d}",
                    "Пагинационный тест — описание для фильтра.",
                    1, 2,
                    "single_elimination", "team", "published", 8,
                    "2026-07-01", "2026-07-05",
                ),
            )
            inserted_ids.append(cur.lastrowid)

        conn.commit()
        yield inserted_ids

    finally:
        conn.close()

        if inserted_ids:
            placeholders = ",".join(["?"] * len(inserted_ids))
            conn2 = get_connection()

            try:
                cur = conn2.cursor()
                cur.execute(
                    f"DELETE FROM tournaments WHERE id IN ({placeholders})",
                    inserted_ids,
                )
                conn2.commit()
            finally:
                conn2.close()
