"""Тесты главной страницы (FR-001)."""

import pytest


@pytest.mark.req("FR-001")
def test_index_returns_200(client):
    """FR-001: главная доступна без авторизации."""
    response = client.get("/")
    assert response.status_code == 200


@pytest.mark.req("FR-001")
def test_index_shows_only_active_tournaments(client):
    """FR-001: отображаются только активные турниры."""
    response = client.get("/")
    body = response.get_data(as_text=True)

    assert "CS2 Championship" in body
    assert "Valorant Masters" in body
    assert "FIFA Solo Cup" in body

    assert "Dota Cup Spring" not in body
    assert "LoL Old Cup" not in body
@pytest.fixture
def empty_tournaments(setup_test_database):
    """Временно делает все турниры неактивными. Восстанавливает после."""
    from db import get_connection

    conn = get_connection()
    saved_statuses: dict[int, str] = {}

    try:
        cur = conn.cursor()
        cur.execute("SELECT id, status FROM tournaments")

        for row in cur.fetchall():
            saved_statuses[row["id"]] = row["status"]

        cur.execute("UPDATE tournaments SET status = 'draft'")
        conn.commit()

        yield

    finally:
        conn.close()
        conn2 = get_connection()

        try:
            cur = conn2.cursor()

            for tid, status in saved_statuses.items():
                cur.execute(
                    "UPDATE tournaments SET status = ? WHERE id = ?",
                    (status, tid),
                )

            conn2.commit()
        finally:
            conn2.close()


@pytest.mark.req("FR-001")
def test_index_empty_db_shows_message(client, empty_tournaments):
    """FR-001 (негатив): нет активных турниров — понятное сообщение."""
    body = client.get("/").get_data(as_text=True)
    assert "Пока нет активных турниров" in body
    assert "CS2 Championship" not in body
