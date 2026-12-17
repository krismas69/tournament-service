"""Application factory для Tournament Service."""

from flask import Flask

from blueprints import admin, auth, tournaments
from config import DevConfig, ProdConfig, TestConfig
from security import check_csrf, generate_csrf_token, get_current_user


CONFIGS = {
    "dev": DevConfig,
    "prod": ProdConfig,
    "test": TestConfig,
}


def create_app(config_name: str = "dev") -> Flask:
    """Создать и настроить экземпляр Flask."""
    if config_name not in CONFIGS:
        raise ValueError(
            f"Неизвестная конфигурация: {config_name}. "
            f"Допустимо: {list(CONFIGS)}"
        )

    app = Flask(__name__)
    app.config.from_object(CONFIGS[config_name]())
    app.json.ensure_ascii = False

    # NFR-003: CSRF на всех POST
    @app.before_request
    def _check_csrf():
        if not app.config.get("CSRF_DISABLED"):
            check_csrf()

    # current_user и csrf_token во всех шаблонах
    @app.context_processor
    def _inject_globals():
        return {
            "current_user": get_current_user(),
            "csrf_token": generate_csrf_token,
        }

    app.register_blueprint(tournaments.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)

    return app


if __name__ == "__main__":
    create_app("dev").run()
