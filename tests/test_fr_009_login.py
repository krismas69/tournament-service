"""Тесты входа и выхода (FR-009)."""

import pytest
from werkzeug.security import generate_password_hash

from db import get_connection


@pytest.fixture
def known_user():
    """Создать пользователя для тестов входа. Удалить после."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (nickname, email, password_hash, role) "
            "VALUES (?, ?, ?, 'player')",
            (
                "loginuser",
                "loginuser@example.com",
                generate_password_hash("mypassword"),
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


@pytest.mark.req("FR-009")
def test_login_success_sets_session(client, known_user):
    """FR-009: успешный вход по email."""
    resp = client.post(
        "/auth/login",
        data={"login": "loginuser@example.com", "password": "mypassword"},
    )
    assert resp.status_code == 302
    with client.session_transaction() as sess:
        assert sess.get("user_id") == known_user


@pytest.mark.req("FR-009")
def test_login_success_by_nickname(client, known_user):
    """FR-009: успешный вход по никнейму."""
    resp = client.post(
        "/auth/login",
        data={"login": "loginuser", "password": "mypassword"},
    )
    assert resp.status_code == 302


@pytest.mark.req("FR-009")
def test_login_wrong_password_shows_unified_error(client, known_user):
    """FR-009 (негатив): неверный пароль."""
    resp = client.post(
        "/auth/login",
        data={"login": "loginuser@example.com", "password": "wrongpass"},
        follow_redirects=True,
    )
    body = resp.get_data(as_text=True)
    assert "Неверный логин или пароль" in body
    assert "Пароль неверный" not in body


@pytest.mark.req("FR-009")
def test_login_nonexistent_email_same_message(client):
    """FR-009 (негатив): несуществующий email."""
    resp = client.post(
        "/auth/login",
        data={"login": "ghost@example.com", "password": "x"},
        follow_redirects=True,
    )
    assert "Неверный логин или пароль" in resp.get_data(as_text=True)


@pytest.mark.req("FR-009")
def test_logout_clears_session(client, known_user):
    """FR-009: logout — session очищен."""
    client.post(
        "/auth/login",
        data={"login": "loginuser@example.com", "password": "mypassword"},
    )
    with client.session_transaction() as sess:
        assert sess.get("user_id") == known_user

    client.post("/auth/logout")
    with client.session_transaction() as sess:
        assert "user_id" not in sess


@pytest.mark.req("FR-009")
def test_profile_requires_login(client):
    """FR-009 (негатив): профиль без входа — redirect."""
    resp = client.get("/auth/profile")
    assert resp.status_code == 302
    assert "/auth/login" in resp.headers["Location"]
