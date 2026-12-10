"""Админ-панель: пользователи, игры, организаторы."""

from flask import Blueprint

bp = Blueprint("admin", __name__, url_prefix="/admin")
