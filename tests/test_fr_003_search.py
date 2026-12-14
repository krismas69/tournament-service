"""Тесты поиска турниров (FR-003)."""

import pytest


@pytest.mark.req("FR-003")
def test_search_finds_by_title(client):
    """FR-003: поиск работает по названию."""
    response = client.get("/?q=CS2")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "CS2 Championship" in body
    assert "Valorant Masters" not in body


@pytest.mark.req("FR-003")
def test_search_finds_by_description(client):
    """FR-003: поиск работает по описанию."""
    response = client.get("/?q=символический")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "CS2 Championship" in body


@pytest.mark.req("FR-003")
def test_search_no_results_message(client):
    """FR-003: при отсутствии результатов выводится сообщение."""
    response = client.get("/?q=zzznonexistentzzz")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Ничего не найдено" in body
    assert "zzznonexistentzzz" in body
