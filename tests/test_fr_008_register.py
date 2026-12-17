"""Тесты регистрации (FR-008)."""

import pytest

from db import get_connection


def _register_data(**overrides):
    base = {
        "nickname": "newplayer",
        "email": "newplayer@example.com",
        "password": "testpass123",
        "password_confirm": "testpass123",
    }
    base.update(overrides)
    return base


@pytest.mark.req("FR-008")
def test_register_success_creates_player(client):
    """FR-008: успешная регистрация создаёт пользователя role=player."""
    resp = client.post(
        "/auth/register",
        data=_register_data(),
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/auth/login" in resp.headers["Location"]

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT role, password_hash FROM users WHERE nickname = 'newplayer'"
        )
        user = cur.fetchone()
        assert user is not None
        assert user["role"] == "player"
        assert user["password_hash"] != "testpass123"
        assert user["password_hash"].startswith(("scrypt:", "pbkdf2:"))
    finally:
        conn.close()


@pytest.mark.req("FR-008")
def test_register_short_nickname_rejected(client):
    """FR-008 (граница): nickname = 2 символа — отклонено."""
    resp = client.post(
        "/auth/register",
        data=_register_data(nickname="ab"),
        follow_redirects=True,
    )
    assert "Никнейм: 3–20 символов" in resp.get_data(as_text=True)


@pytest.mark.req("FR-008")
def test_register_short_password_rejected(client):
    """FR-008 (граница): пароль = 7 символов — отклонено."""
    resp = client.post(
        "/auth/register",
        data=_register_data(password="test123", password_confirm="test123"),
        follow_redirects=True,
    )
    assert "Пароль: минимум 8 символов" in resp.get_data(as_text=True)


@pytest.mark.req("FR-008")
def test_register_password_mismatch_rejected(client):
    """FR-008 (негатив): пароли не совпадают — отклонено."""
    resp = client.post(
        "/auth/register",
        data=_register_data(password_confirm="different123"),
        follow_redirects=True,
    )
    assert "Пароли не совпадают" in resp.get_data(as_text=True)


@pytest.mark.req("FR-008")
def test_register_duplicate_email_rejected(client):
    """FR-008 (негатив): email уже занят — отклонено."""
    resp = client.post(
        "/auth/register",
        data=_register_data(nickname="anotherplayer", email="admin@example.com"),
        follow_redirects=True,
    )
    assert "Никнейм или email уже заняты" in resp.get_data(as_text=True)


@pytest.mark.req("FR-008")
def test_register_invalid_email_rejected(client):
    """FR-008 (негатив): email без @ — отклонено."""
    resp = client.post(
        "/auth/register",
        data=_register_data(email="not-an-email"),
        follow_redirects=True,
    )
    assert "Введите корректный email" in resp.get_data(as_text=True)
