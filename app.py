"""Application factory для Tournament Service."""

from flask import Flask

from blueprints import admin, auth, tournaments
from config import DevConfig, ProdConfig, TestConfig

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

    app.register_blueprint(tournaments.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)

    return app


if __name__ == "__main__":
    create_app("dev").run()
