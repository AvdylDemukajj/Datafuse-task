# mini-app-api

FastAPI service for the distributed mini app.

## Local development

```bash
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Tests

Requires PostgreSQL reachable via `DATABASE_URL` (defaults to `localhost:5432`).

```bash
pytest -v
```
