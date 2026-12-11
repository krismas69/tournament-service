"""Публичные страницы: главная, карточка турнира, история."""

from flask import Blueprint, render_template

bp = Blueprint("tournaments", __name__)


@bp.route("/")
def index():
    """Главная страница."""
    return render_template("tournaments/index.html")
