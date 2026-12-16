"""Тесты сортировки турниров (FR-004)."""

import sqlite3
from contextlib import closing

import pytest


@pytest.fixture
def tournament_dates(setup_test_database):
    """Устанавливает разные даты для проверки сортировки."""
    dates = [
        ("2026-05-01 10:00:00", "CS2 Championship"),
        ("2026-06-01 10:00:00", "Valorant Masters"),
        ("2026-07-01 10:00:00", "FIFA Solo Cup"),
    ]

    with closing(sqlite3.connect(setup_test_database)) as conn, conn:
        conn.executemany(
            "UPDATE tournaments SET created_at = ? WHERE title = ?",
            dates,
        )


def assert_title_order(response, titles):
    """Проверяет порядок турниров на странице."""
    body = response.get_data(as_text=True)
    positions = [body.index(title) for title in titles]
    assert positions == sorted(positions)


@pytest.mark.req("FR-004")
def test_sort_title_ascending(client):
    response = client.get("/?sort=title_asc")

    assert response.status_code == 200
    assert_title_order(
        response,
        ["CS2 Championship", "FIFA Solo Cup", "Valorant Masters"],
    )


@pytest.mark.req("FR-004")
def test_sort_title_descending(client):
    response = client.get("/?sort=title_desc")

    assert response.status_code == 200
    assert_title_order(
        response,
        ["Valorant Masters", "FIFA Solo Cup", "CS2 Championship"],
    )


@pytest.mark.req("FR-004")
def test_sort_newest_first(client, tournament_dates):
    response = client.get("/?sort=new_desc")

    assert_title_order(
        response,
        ["FIFA Solo Cup", "Valorant Masters", "CS2 Championship"],
    )


@pytest.mark.req("FR-004")
def test_sort_oldest_first(client, tournament_dates):
    response = client.get("/?sort=new_asc")

    assert_title_order(
        response,
        ["CS2 Championship", "Valorant Masters", "FIFA Solo Cup"],
    )


@pytest.mark.req("FR-004")
def test_invalid_sort_falls_back_to_default(client):
    default = client.get("/")
    invalid = client.get("/?sort=hack")

    assert invalid.status_code == 200
    assert invalid.data == default.data


@pytest.mark.req("FR-004")
def test_sort_sql_injection_is_ignored(client):
    response = client.get("/?sort=%28SELECT%20SLEEP%285%29%29")

    assert response.status_code == 200
@pytest.mark.req("FR-004")
def test_sort_new_desc_orders_by_created(client, many_tournaments):
    """FR-004 (позитив): new_desc — самый новый турнир первым."""
    from db import get_connection

    conn = get_connection()
    try:
        for i, tid in enumerate(many_tournaments):
            conn.execute(
                "UPDATE tournaments SET created_at = ? WHERE id = ?",
                (f"2026-07-01 00:00:{i:02d}", tid),
            )
        conn.commit()
    finally:
        conn.close()

    body = client.get(
        "/?sort=new_desc&q=TEST-PAGINATION-"
    ).get_data(as_text=True)

    idx_09 = body.find("TEST-PAGINATION-09")
    idx_08 = body.find("TEST-PAGINATION-08")
    assert idx_09 != -1 and idx_08 != -1
    assert idx_09 < idx_08


@pytest.mark.req("FR-004")
def test_sort_title_asc_orders_alphabetically(client, many_tournaments):
    """FR-004 (позитив): title_asc — А→Я."""
    body = client.get(
        "/?sort=title_asc&q=TEST-PAGINATION-"
    ).get_data(as_text=True)

    idx_00 = body.find("TEST-PAGINATION-00")
    idx_01 = body.find("TEST-PAGINATION-01")
    assert idx_00 != -1 and idx_01 != -1
    assert idx_00 < idx_01


@pytest.mark.req("FR-004")
def test_sort_by_title_desc(client, many_tournaments):
    """FR-004 (позитив): title_desc — Я→А."""
    body = client.get(
        "/?sort=title_desc&q=TEST-PAGINATION-"
    ).get_data(as_text=True)

    idx_08 = body.find("TEST-PAGINATION-08")
    idx_09 = body.find("TEST-PAGINATION-09")
    assert idx_08 != -1 and idx_09 != -1
    assert idx_09 < idx_08
