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
@pytest.mark.req("FR-003")
def test_search_empty_string_returns_all(client):
    """FR-003 (граница): пустой q — фильтр не применяется."""
    response = client.get("/?q=")
    body = response.get_data(as_text=True)
    # Все 3 активных в seed
    assert "CS2 Championship" in body
    assert "Valorant Masters" in body


@pytest.mark.req("FR-003")
def test_search_special_chars_does_not_crash(client):
    """FR-003 (негатив): спецсимволы в q — 200, не 500."""
    # %, _, \\ в LIKE — спецсимволы; _ — wildcard на один символ
    response = client.get("/?q=%25_%5C%27")
    assert response.status_code == 200


@pytest.mark.req("FR-003")
def test_search_very_long_query_does_not_crash(client):
    """FR-003 (негатив): очень длинный q — 200, не 500."""
    long_q = "a" * 5000
    response = client.get(f"/?q={long_q}")
    assert response.status_code == 200
