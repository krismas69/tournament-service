"""Публичные страницы: главная, карточка турнира, история."""

from flask import Blueprint

bp = Blueprint("tournaments", __name__)


@bp.route("/")
def index() -> str:
    """Главная страница (заглушка до занятия 6)."""
    return "Tournament Service: ok"
