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
