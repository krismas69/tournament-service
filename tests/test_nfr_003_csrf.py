"""Тест CSRF-защиты (NFR-003)."""

import pytest
from werkzeug.security import generate_password_hash

from db import get_connection


@pytest.fixture
def csrf_enabled(client):
    """Включить CSRF на время теста, потом выключить."""
    client.application.config["CSRF_DISABLED"] = False
    yield
    client.application.config["CSRF_DISABLED"] = True


@pytest.mark.req("NFR-003")
def test_post_without_csrf_token_returns_403(client, csrf_enabled):
    """NFR-003: POST без CSRF — 403."""
    resp = client.post(
        "/auth/login",
        data={"login": "x", "password": "y"},
    )
    assert resp.status_code == 403


@pytest.mark.req("NFR-003")
def test_post_with_csrf_token_from_session_succeeds(
    client, csrf_enabled, known_user
):
    """NFR-003: POST с валидным токеном — проходит."""
    client.get("/auth/login")
    with client.session_transaction() as sess:
        token = sess["csrf_token"]

    resp = client.post(
        "/auth/login",
        data={
            "login": "csrfuser@example.com",
            "password": "cspass123",
            "csrf_token": token,
        },
    )
    assert resp.status_code == 302


@pytest.fixture
def known_user():
    """Создать пользователя для проверки CSRF."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (nickname, email, password_hash, role) "
            "VALUES (?, ?, ?, 'player')",
            (
                "csrfuser",
                "csrfuser@example.com",
                generate_password_hash("cspass123"),
            ),
        )
        uid = cur.lastrowid
        conn.commit()
    finally:
        conn.close()

    try:
        yield uid
    finally:
        conn2 = get_connection()
        try:
            cur = conn2.cursor()
            cur.execute("DELETE FROM users WHERE id = ?", (uid,))
            conn2.commit()
        finally:
            conn2.close()
