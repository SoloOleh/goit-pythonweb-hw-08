# Contacts API (FastAPI + PostgreSQL + SQLAlchemy + Alembic)

Є два способи запуску: локально (Poetry) або повністю в Docker.

## Варіант A — локально (Poetry)

```bash
poetry install
docker compose up -d db
cp .env.example .env
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload
# Swagger: http://127.0.0.1:8000/docs
```

## Варіант B — усе в Docker (включно з app)

```bash
docker compose up --build
# Swagger: http://127.0.0.1:8000/docs
```

У цьому режимі `app` під’єднується до БД за внутрішнім ім’ям сервісу `db` (див. `docker-compose.yml`).

## Ендпоінти

- `POST    /api/contacts/`
- `GET     /api/contacts/`
- `GET     /api/contacts/{id}`
- `PUT     /api/contacts/{id}`
- `DELETE  /api/contacts/{id}`
- `GET     /api/contacts/birthdays/upcoming?days=7`

## Alembic

- `poetry run alembic upgrade head` — застосувати міграції
- у Docker це робиться автоматично в `start.sh` перед запуском uvicorn
