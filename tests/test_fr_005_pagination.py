"""Тесты пагинации (FR-005)."""

import pytest


@pytest.mark.req("FR-005")
def test_pagination_page_999_returns_last_page(client):
    """FR-005: page=999 — последняя страница."""
    response = client.get("/?page=999")

    assert response.status_code == 200

    body = response.get_data(as_text=True)
    assert "CS2 Championship" in body


@pytest.mark.req("FR-005")
def test_pagination_page_abc_falls_back_to_1(client):
    """FR-005: page=abc — первая страница."""
    response = client.get("/?page=abc")

    assert response.status_code == 200
