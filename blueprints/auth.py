"""Аутентификация: регистрация, вход, выход, профиль (FR-008, FR-009)."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_connection
from security import login_required


bp = Blueprint("auth", __name__, url_prefix="/auth")


def _validate_registration(
    nickname: str, email: str, password: str, confirm: str
) -> list[str]:
    """Валидация формы регистрации. Возвращает список ошибок."""
    errors: list[str] = []

    if not (3 <= len(nickname) <= 20):
        errors.append("Никнейм: 3–20 символов")
    elif not all(c.isascii() and (c.isalnum() or c == "_") for c in nickname):
        errors.append("Никнейм: только латиница, цифры и _")

    if "@" not in email or "." not in email.split("@")[-1]:
        errors.append("Введите корректный email")

    if len(password) < 8:
        errors.append("Пароль: минимум 8 символов")
    if password != confirm:
        errors.append("Пароли не совпадают")

    return errors


@bp.route("/register", methods=["GET", "POST"])
def register():
    """FR-008: регистрация игрока."""
    if request.method == "POST":
        nickname = request.form.get("nickname", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("password_confirm", "")

        errors = _validate_registration(nickname, email, password, confirm)

        if not errors:
            conn = get_connection()
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT id FROM users WHERE nickname = ? COLLATE NOCASE OR email = ?",
                    (nickname, email),
                )
                if cur.fetchone():
                    errors.append("Никнейм или email уже заняты")
                else:
                    cur.execute(
                        "INSERT INTO users (nickname, email, password_hash, role) "
                        "VALUES (?, ?, ?, 'player')",
                        (nickname, email, generate_password_hash(password)),
                    )
                    conn.commit()
            finally:
                conn.close()

        if not errors:
            flash("Регистрация успешна. Войдите в систему.", "success")
            return redirect(url_for("auth.login"))

        for err in errors:
            flash(err, "error")

    return render_template("auth/register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    """FR-009: вход по email или никнейму."""
    if request.method == "POST":
        login_value = request.form.get("login", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT id, nickname, password_hash FROM users "
                "WHERE nickname = ? COLLATE NOCASE OR email = ?",
                (login_value, login_value),
            )
            user = cur.fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            flash(f"С возвращением, {user['nickname']}!", "success")
            return redirect(url_for("tournaments.index"))

        flash("Неверный логин или пароль", "error")

    return render_template("auth/login.html")


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """FR-009: выход."""
    session.clear()
    flash("Вы вышли из системы", "success")
    return redirect(url_for("tournaments.index"))


@bp.route("/profile")
@login_required
def profile():
    """FR-010 (частично): просмотр профиля. Редактирование — занятие 11."""
    return render_template("auth/profile.html")
