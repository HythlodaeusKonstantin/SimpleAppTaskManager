# HTMX Todo App (FastAPI + Postgres)

Простое приложение "список задач" на FastAPI с фронтендом на HTMX. Данные сохраняются в PostgreSQL.

## Быстрый старт (Docker Compose)

Требования: Docker и Docker Compose.

```bash
docker compose up -d --build
```

Откройте `http://localhost:8000`.

## Переменные окружения

- `DATABASE_URL` — строка подключения SQLAlchemy (по умолчанию задаётся в `docker-compose.yml`). Пример:
  `postgresql+asyncpg://postgres:postgres@db:5432/todos`

## Структура

- `app/main.py` — FastAPI-приложение и маршруты
- `app/models.py` — модели SQLAlchemy
- `app/db.py` — инициализация БД, сессия, создание таблиц
- `app/templates` — Jinja2-шаблоны (полн. страница и htmx-партиалы)
- `app/static` — стили
- `Dockerfile`, `docker-compose.yml` — контейнеризация

## Локальная разработка без Docker (опционально)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
export DATABASE_URL=sqlite+aiosqlite:///./dev.db  # Windows: set DATABASE_URL=...
uvicorn app.main:app --reload
``` 