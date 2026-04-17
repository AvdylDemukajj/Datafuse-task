# Datafuse Mini Platform

Distributed background computation demo built with FastAPI, Celery, PostgreSQL, Redis, and Next.js.

## Overview

This repository demonstrates an end-to-end asynchronous processing flow:

- Users submit a numeric workload from the web UI.
- The API creates a job and fan-outs subtasks through Celery.
- Workers process values in parallel and aggregate the final result.
- Job status, progress, and outputs are persisted in PostgreSQL.
- The frontend polls by `jobId` and renders live progress and final output.

It is designed as a production-style demo with clear architecture, CI checks, and infrastructure docs.

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, Alembic, Pydantic
- **Async processing:** Celery + Redis (broker + result backend for chords)
- **Database:** PostgreSQL
- **Frontend:** Next.js 15, React 18, Chakra UI, Framer Motion
- **Containers:** Docker Compose
- **CI/CD:** GitHub Actions (compose validation, API tests, Terraform validation)
- **Infra:** Terraform modules for AWS ECR + GitHub OIDC role

## Architecture

### High-level flow

1. `POST /api/v1/jobs` creates a job and task rows in PostgreSQL.
2. API enqueues `dispatch_job` to Celery.
3. Worker executes `group(compute_value)` and `chord(..., aggregate_results)`.
4. Progress is updated in DB while tasks run.
5. UI polls `GET /api/v1/jobs/{jobId}` until terminal state (`succeeded` or `failed`).

### Service map

| Service | Role | Default Port |
| --- | --- | --- |
| `web` | Next.js frontend | `3000` |
| `api` | FastAPI HTTP API | `8000` |
| `worker` | Celery worker | internal |
| `postgres` | Primary database | `5432` |
| `redis` | Celery broker/result backend | `6379` |
| `pgweb` | PostgreSQL browser (local) | `8080` |

## Repository Structure

```text
apps/
  api/                  FastAPI + Celery + Alembic + tests
  web/                  Next.js UI + Playwright e2e tests
docs/architecture/      Data model and AWS deployment docs
infra/terraform/        AWS ECR + GitHub OIDC Terraform module
.github/workflows/      CI and deploy workflows
docker-compose.yml      Local full-stack orchestration
```

## Quick Start (Local)

### Prerequisites

- Docker + Docker Compose
- Optional local dev tools:
  - Python 3.12+ (for direct API dev)
  - Node.js 20+ (for direct web dev)

### Run full stack

```bash
docker compose up --build
```

Open:

- Web UI: [http://localhost:3000](http://localhost:3000)
- API docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- API health: [http://localhost:8000/health](http://localhost:8000/health)
- API readiness: [http://localhost:8000/health/ready](http://localhost:8000/health/ready)
- pgweb: [http://localhost:8080](http://localhost:8080)

## API Endpoints

- `POST /api/v1/jobs`
  - Request:
    - `numbers`: `number[]`
    - `operation`: `"square" | "double"`
  - Response: `202 Accepted` with `{ "jobId": "<uuid>" }`
- `GET /api/v1/jobs/{jobId}`
  - Returns status, progress, optional result, optional error, and task details

Example create job:

```bash
curl -s -X POST http://localhost:8000/api/v1/jobs \
  -H "Content-Type: application/json" \
  -d '{"numbers":[1,2,3,4],"operation":"square"}'
```

## Testing

### API tests

```bash
cd apps/api
python -m pip install -e ".[dev]"
alembic upgrade head
pytest -v
```

### Web e2e tests (Playwright)

```bash
cd apps/web
npm ci
npx playwright install
RUN_E2E=1 npm run test:e2e
```

> On PowerShell use: `$env:RUN_E2E="1"; npm run test:e2e`

## CI Pipelines

The main CI workflow includes:

- Terraform formatting + validation (`infra/terraform`)
- Docker Compose syntax validation
- API integration tests with PostgreSQL and Redis services

See: `.github/workflows/ci.yml`

## Infrastructure (AWS)

The Terraform module under `infra/terraform` provisions:

- ECR repositories for API and Web images
- GitHub OIDC provider and deploy role (no static AWS keys)
- Optional ECS deploy policy attachments

Reference docs:

- `infra/terraform/README.md`
- `docs/architecture/aws-deployment.md`

## Environment Variables (Key)

- `DATABASE_URL`
- `CELERY_BROKER_URL` (Redis DB 0)
- `CELERY_RESULT_BACKEND` (Redis DB 1)
- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_DATABASE_UI_URL`

Compose supports overridable ports via:
`POSTGRES_PORT`, `REDIS_PORT`, `API_PORT`, `WEB_PORT`, `PGWEB_PORT`.

## Troubleshooting

- **UI cannot fetch job status**
  - Check `http://localhost:8000/health/ready`
  - Verify `NEXT_PUBLIC_API_BASE_URL`
- **Job stuck in running**
  - Inspect `docker compose logs worker -f`
  - Ensure `CELERY_RESULT_BACKEND` is set (required for chord completion)
- **DB connectivity issues**
  - Inspect `docker compose logs api`
  - Validate `DATABASE_URL` and postgres health

## Production Notes

This project is a demo baseline. Before production use, add:

- AuthN/AuthZ
- secret rotation and hardened IAM
- private networking + TLS everywhere
- full observability (metrics, tracing, alerting)
- rate limiting and abuse controls

## License

Educational/demo usage.
