"""Тесты пагинации (FR-005): классы эквивалентности и границы."""

import pytest


@pytest.mark.req("FR-005")
def test_page_1_returns_200(client, many_tournaments):
    """FR-005 (позитив): page=1 — валидный класс, 200."""
    response = client.get("/?page=1")
    assert response.status_code == 200


@pytest.mark.req("FR-005")
def test_page_0_falls_back_to_1(client, many_tournaments):
    """FR-005 (граница): page=0 — приводится к 1."""
    response = client.get("/?page=0&sort=title_asc")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "TEST-PAGINATION-00" in body


@pytest.mark.req("FR-005")
def test_page_negative_falls_back_to_1(client, many_tournaments):
    """FR-005 (граница): page=-5 — приводится к 1."""
    response = client.get("/?page=-5")
    assert response.status_code == 200


@pytest.mark.req("FR-005")
def test_page_abc_falls_back_to_1(client, many_tournaments):
    """FR-005 (негатив): page=abc — не число, приводится к 1."""
    response = client.get("/?page=abc")
    assert response.status_code == 200


@pytest.mark.req("FR-005")
def test_page_999_returns_last_page(client, many_tournaments):
    """FR-005 (граница): page=999 — приводится к последней."""
    response = client.get("/?page=999&sort=title_asc")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "Valorant Masters" in body
    assert "TEST-PAGINATION-00" not in body


@pytest.mark.req("FR-005")
def test_page_2_has_different_items(client, many_tournaments):
    """FR-005 (позитив): page=2 не повторяет page=1."""
    body_p1 = client.get("/?page=1&sort=title_asc").get_data(as_text=True)
    body_p2 = client.get("/?page=2&sort=title_asc").get_data(as_text=True)

    assert "TEST-PAGINATION-00" in body_p1
    assert "TEST-PAGINATION-00" not in body_p2


@pytest.mark.req("FR-005")
def test_pagination_preserves_filters_in_url(client, many_tournaments):
    """FR-005 (позитив): url_for сохраняет q, game, sort при переходе."""
    response = client.get("/?q=тест&game=1&sort=title_asc&page=2")
    body = response.get_data(as_text=True)

    assert "q=" in body
    assert "game=" in body
    assert "sort=" in body
