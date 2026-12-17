"""CSRF-защита и декоратор @login_required."""

import secrets
from functools import wraps

from flask import abort, flash, redirect, request, session, url_for

from db import get_connection


def generate_csrf_token() -> str:
    """Вернуть CSRF-токен для сессии (создать при первом вызове)."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


def check_csrf() -> None:
    """Проверить CSRF-токен на POST. Вызывается из before_request."""
    if request.method != "POST":
        return
    token_from_form = request.form.get("csrf_token", "")
    token_from_session = session.get("csrf_token", "")
    if not token_from_form or token_from_form != token_from_session:
        abort(403, description="CSRF token missing or invalid")


def login_required(view):
    """Пускать только авторизованных. Иначе — flash + redirect на /auth/login."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Войдите, чтобы открыть эту страницу", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapper


def get_current_user() -> dict | None:
    """Текущий пользователь из БД по session['user_id'], или None."""
    user_id = session.get("user_id")
    if not user_id:
        return None
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, nickname, email, role FROM users WHERE id = ?",
            (user_id,),
        )
        user = cur.fetchone()
        return dict(user) if user is not None else None
    finally:
        conn.close()
