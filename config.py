"""Конфигурации приложения: dev, prod, test."""

import os

from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    """Общие настройки."""

    SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
    DB_PATH = os.getenv("DB_PATH", "instance/tournament.db")
    PER_PAGE = 6
    CSRF_DISABLED = False


class DevConfig(BaseConfig):
    """Для локальной разработки."""

    DEBUG = True
    SECRET_KEY = BaseConfig.SECRET_KEY or "dev-only-secret-key"


class TestConfig(BaseConfig):
    """Для автоматического тестирования."""

    TESTING = True
    DEBUG = False
    SECRET_KEY = "test-secret"
    CSRF_DISABLED = True


class ProdConfig(BaseConfig):
    """Для production."""

    DEBUG = False

    def __init__(self) -> None:
        if not self.SECRET_KEY:
            raise RuntimeError(
                "FLASK_SECRET_KEY не задан в .env — production не запускается"
            )
