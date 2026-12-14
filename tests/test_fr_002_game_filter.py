"""Тесты фильтра по игре (FR-002)."""

import pytest


@pytest.mark.req("FR-002")
def test_filter_by_cs2_shows_only_cs2(client, games_map):
    """FR-002: фильтр возвращает турниры выбранной игры."""
    cs2_id = games_map["CS2"]

    response = client.get(f"/?game={cs2_id}")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "CS2 Championship" in body
    assert "Valorant Masters" not in body


@pytest.mark.req("FR-002")
def test_filter_by_nonexistent_game_returns_empty(client):
    """FR-002: несуществующая игра возвращает пустой результат."""
    response = client.get("/?game=99999")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "По выбранной игре пока нет активных турниров." in body
