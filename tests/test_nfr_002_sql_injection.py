"""Тесты защиты от SQL-инъекций (NFR-002)."""

import pytest

from db import get_connection


@pytest.mark.req("NFR-002")
def test_or_1_equals_1_returns_no_bypass(client):
    """NFR-002: SQL-инъекция не обходит поиск."""
    response = client.get(
        "/",
        query_string={"q": "' OR '1'='1"},
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Ничего не найдено" in body


@pytest.mark.req("NFR-002")
def test_drop_table_is_not_executed(client):
    """NFR-002: DROP TABLE не выполняется через поиск."""
    response = client.get(
        "/",
        query_string={"q": "'; DROP TABLE tournaments; --"},
    )

    assert response.status_code == 200

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS cnt FROM tournaments")
        assert cursor.fetchone()["cnt"] >= 3
    finally:
        conn.close()
