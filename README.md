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

| Роль | Никнейм | Пароль |
|---|---|---|
| Администратор | admin | admin12345 |
| Организатор | organizer1 | org12345 |
| Организатор | organizer2 | org12345 |
| Капитан Team Alpha | captain1 | captain123 |
| Капитан Team Beta | captain2 | captain123 |
| Игрок | player1 | player123 |
| Игрок | player2 | player123 |
| Игрок | player3 | player123 |
| Игрок | player4 | player123 |

Аккаунты предназначены только для тестирования.
Пароли в базе данных хранятся в хешированном виде.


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
## БД

Схема — `schema.sql`, тестовые данные — `seed.py`.

Используется SQLite. Файл базы данных — `instance/tournament.db`.

### Развернуть с нуля

```bash
python -c "from pathlib import Path; from db import get_connection; conn = get_connection(setup=True); conn.executescript(Path('schema.sql').read_text(encoding='utf-8')); conn.commit(); conn.close()"
python seed.py
```

### Пересоздать с нуля

1. Остановить приложение и закрыть DB Browser for SQLite.
2. Создать резервную копию `instance/tournament.db`.
3. Удалить исходный файл базы данных.
4. Повторить команды развёртывания.

Повторный запуск `seed.py` не создаёт дубликаты.

Файл базы данных не отслеживается Git.
## Фильтры главной

- `?q=<строка>` — поиск по названию и описанию (LIKE, без учёта регистра латиницы в SQLite).
- `?game=<id>` — фильтр по игре.
- `?sort=new_desc|new_asc|title_asc|title_desc` — сортировка (белый список).
- `?page=<N>` — пагинация, 6 турниров на страницу (`PER_PAGE` в `config.py`).

Все параметры комбинируются. Некорректные значения сортировки заменяются значением по умолчанию.

## SQL-безопасность

SQL-запросы параметризованы через `?`.
Пользовательские значения передаются отдельно от SQL.

### Аудит

- where_sql формируется из заранее заданных условий.
- order_sql берётся из белого списка SORTS.
- Пользовательский ввод передаётся через параметры.

### Least privilege

Ограничения реализованы через sqlite3.set_authorizer().

- Разрешены SELECT, INSERT, UPDATE, DELETE.
- Запрещены DROP TABLE, CREATE TABLE, ALTER TABLE, ATTACH DATABASE.
- Для создания схемы используется get_connection(setup=True).

Ограничения действуют на уровне соединения SQLite.

### Защита от SQL-инъекций

- Параметризация SQL-запросов.
- Белый список сортировки.
- Минимальные права доступа.
- Проверка исходного кода.
- Тестирование безопасности.

### Матрица покрытия (FR → тесты)

| FR / NFR | Файл | Тесты |
|---|---|---:|
| FR-001 | `test_fr_001_tournament_index.py` | 3 |
| FR-002 | `test_fr_002_game_filter.py` | 2 |
| FR-003 | `test_fr_003_search.py` | 6 |
| FR-004 | `test_fr_004_sorting.py` | 9 |
| FR-005 | `test_fr_005_pagination.py` | 7 |
| FR-008 | `test_fr_008_register.py` | 6 |
| FR-009 | `test_fr_009_login.py` | 6 |
| NFR-001 | Проверяется в FR-008 | — |
| NFR-002 | `test_nfr_002_sql_injection.py` | 2 |
| NFR-003 | `test_nfr_003_csrf.py` | 2 |
| **Итого** | | **43** |

Обновляется при добавлении тестов.

### Результаты покрытия кода

- Количество тестов: 29.
- Общее покрытие проверяемых модулей: 95%.
- Покрытие blueprints/tournaments.py: 100%.
- Минимальное покрытие по NFR-011: 60%.

Команда проверки покрытия:

`python -m pytest --cov=blueprints --cov=app --cov=db --cov-report=term-missing -v`

### Результаты тестирования (занятие 10)

- Всего тестов: 43.
- Успешно пройдено: 43.
- Покрытие blueprints и security: 94%.
- Покрытие blueprints/auth.py: 97%.
- Покрытие blueprints/tournaments.py: 100%.
- Покрытие security.py: 79%.
- Требование NFR-011: не менее 60%.

Команда для проверки покрытия:

```bash
python -m pytest --cov=blueprints --cov=security --cov-report=term-missing
```

## Аутентификация

- Регистрация: `/auth/register` — никнейм 3–20, email, пароль ≥ 8.
- Вход: `/auth/login` — по email **или** никнейму.
- Выход: `POST /auth/logout` — очищает сессию.
- Профиль: `/auth/profile` — только для авторизованных (`@login_required`).

Пароли хранятся только как хеш (scrypt, Werkzeug), NFR-001.

### CSRF

Токен генерируется в `session['csrf_token']` при первом рендере формы.
Вставляется в **каждую** POST-форму.
Проверяется в `@app.before_request` для **всех** POST (NFR-003).

`CSRF_DISABLED=True` — **только** в `TestConfig`, для удобства тестов.
