
"""Публичные страницы: главная, карточка турнира, история."""

from flask import Blueprint, current_app, render_template, request

from db import get_connection


bp = Blueprint("tournaments", __name__)


# Белый список разрешённых вариантов сортировки.
SORTS = {
    "new_desc": "t.created_at DESC",
    "new_asc": "t.created_at ASC",
    "title_asc": "t.title ASC",
    "title_desc": "t.title DESC",
}


def _parse_page(raw: str) -> int:
    """Проверить номер страницы."""
    return int(raw) if raw.isdigit() and int(raw) > 0 else 1


def _parse_game(raw: str) -> int:
    """Проверить ID игры."""
    return int(raw) if raw.isdigit() else 0


@bp.route("/")
def index():
    """Главная: список опубликованных турниров (FR-001..FR-005)."""
    q = request.args.get("q", "").strip()
    game_id = _parse_game(request.args.get("game", "0"))

    # Проверяем сортировку по белому списку.
    sort = request.args.get("sort", "new_desc")
    if sort not in SORTS:
        sort = "new_desc"

    order_sql = SORTS[sort]

    page = _parse_page(request.args.get("page", "1"))
    per_page = current_app.config["PER_PAGE"]

    where_parts = ["t.status IN ('published', 'in_progress')"]
    params: list = []

    # Поиск по названию и описанию.
    if q:
        where_parts.append(
            "(t.title LIKE ? OR t.description LIKE ?)"
        )
        params += [f"%{q}%", f"%{q}%"]

    # Фильтр по игре.
    if game_id:
        where_parts.append("t.game_id = ?")
        params.append(game_id)

    where_sql = " AND ".join(where_parts)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Получаем список игр.
        cursor.execute(
            "SELECT id, name FROM games ORDER BY name"
        )
        games = cursor.fetchall()

        # Считаем количество турниров с учётом фильтров.
        cursor.execute(
            f"SELECT COUNT(*) AS total "
            f"FROM tournaments t "
            f"WHERE {where_sql}",
            params,
        )
        total = cursor.fetchone()["total"]

        # Рассчитываем количество страниц.
        total_pages = max(
            1,
            (total + per_page - 1) // per_page,
        )

        # Если страница слишком большая, открываем последнюю.
        page = min(page, total_pages)
        offset = (page - 1) * per_page

        # Получаем турниры с сортировкой и пагинацией.
        cursor.execute(
            f"SELECT t.id, t.title, t.description, t.status, t.start_date, "
            f"t.registration_type, g.name AS game_name "
            f"FROM tournaments t "
            f"JOIN games g ON g.id = t.game_id "
            f"WHERE {where_sql} "
            f"ORDER BY {order_sql} "
            f"LIMIT ? OFFSET ?",
            params + [per_page, offset],
        )

        tournaments = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        "tournaments/index.html",
        tournaments=tournaments,
        games=games,
        total=total,
        total_pages=total_pages,
        page=page,
        per_page=per_page,
        q=q,
        game_id=game_id,
        sort=sort,
    )
