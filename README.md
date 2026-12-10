# Tournament Service

Сервис по организации соревнований по киберспорту.
Учебный проект (СПО, направление «Информационные системы и программирование»).

## Стек

- Python 3.11+, Flask 3.x, Jinja2
- SQLite 3 (Python sqlite3)
- pytest, ruff
- Docker, GitHub Actions, Caddy

## Установка

1. Создать виртуальное окружение:
   `python3 -m venv venv`
2. Активировать виртуальное окружение:
   - Windows: `venv\Scripts\activate`
   - Linux/macOS: `source venv/bin/activate`
3. Установить зависимости:
   `pip install -r requirements.txt`
4. Скопировать `.env.example` в `.env`.
5. Сгенерировать секретный ключ:
   `python -c "import secrets; print(secrets.token_hex(32))"`
6. Записать полученный ключ в `FLASK_SECRET_KEY` в файле `.env`.

## Запуск (локально)

1. Активировать виртуальное окружение.
2. Запустить приложение одним из способов:
   - `python app.py`
   - `flask --app app run --debug`
3. Открыть http://127.0.0.1:5000/

## Переключение конфигурации

- `create_app('dev')` — разработка, `DEBUG=True`.
- `create_app('test')` — тестирование, `TESTING=True`.
- `create_app('prod')` — production, `DEBUG=False`,
  требует `FLASK_SECRET_KEY`.

## Архитектура приложения

- `app.py` — фабрика приложения create_app().
- `config.py` — конфигурации dev, prod и test.
- `db.py` — подключение к SQLite.
- `blueprints/tournaments.py` — публичные страницы турниров.
- `blueprints/auth.py` — аутентификация и профиль.
- `blueprints/admin.py` — административная панель.

## База данных

Используется SQLite через встроенный модуль `sqlite3`.

Путь к базе данных задаётся переменной `DB_PATH` в `.env`.

По умолчанию: `instance/tournament.db`.

Создание таблиц и заполнение тестовыми данными — занятие 5.

## Проверка качества кода

Локальная проверка:

`ruff check .`

Проверка создания приложения:

`python -c "from app import create_app; create_app('test')"`

Автоматические проверки выполняются через GitHub Actions
при создании Pull Request и обновлении ветки main.

## Безопасность

- Файл `.env` не отслеживается Git.
- Секретный ключ хранится в переменных окружения.
- В production режим DEBUG отключён.
- Ветка main защищена обязательным ревью и проверкой CI.

## Тестовые аккаунты

_(будут добавлены в seed на занятии 5)_

## Требования

См. `docs/ТЗ.md` — источник правды по FR/NFR.
## UI

- `base.html` + `partials/{header,footer,flash}.html` — единый каркас страниц.
- **Mobile-first** CSS: base-стили для `< 480px`, расширения через `@media (min-width: …)`.
- **Тёмная / светлая тема** через `data-theme` на `<html>`:
  - приоритет: `localStorage` → `prefers-color-scheme` → `light`;
  - inline-скрипт в `<head>` предотвращает FOUC;
  - переключение — кнопка `#theme-toggle` в хедере.
- **Burger-меню** на `< 768px`, горизонтальное на `≥ 768px`.
- **Прогрессивное улучшение:** без JS тема — светлая, меню — плоский список, страница полностью работоспособна.
