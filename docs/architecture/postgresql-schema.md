# PostgreSQL schema (jobs + parallel child tasks)

This document is the **authoritative schema plan** for durable job state. It matches the Alembic migrations under `apps/api/alembic/versions/` and the SQLAlchemy models under `apps/api/app/models/`.

## `jobs`

| Column | Type | Notes |
| --- | --- | --- |
| `job_id` | `UUID` | Primary key |
| `status` | `VARCHAR(32)` | `queued`, `running`, `succeeded`, `failed` |
| `numbers` | `JSONB` | Input list (job payload) |
| `operation` | `VARCHAR(32)` | `square` or `double` |
| `progress_total` | `INTEGER` | Fan-out count |
| `progress_completed` | `INTEGER` | Completed child units |
| `submitted_at` | `TIMESTAMPTZ` | Server default `now()` |
| `started_at` | `TIMESTAMPTZ` | Nullable |
| `completed_at` | `TIMESTAMPTZ` | Nullable |
| `error_message` | `TEXT` | Nullable |
| `result` | `JSONB` | Nullable; shape `{ "items": number[], "sum": number }` |

## `job_tasks`

| Column | Type | Notes |
| --- | --- | --- |
| `id` | `UUID` | Primary key (stable id for each parallel unit) |
| `job_id` | `UUID` | FK → `jobs.job_id` (`ON DELETE CASCADE`) |
| `index` | `INTEGER` | Ordering key for fan-out (0..n-1) |
| `celery_task_id` | `VARCHAR(255)` | Nullable broker/worker correlation |
| `status` | `VARCHAR(32)` | Per-child lifecycle |
| `output` | `INTEGER` | Nullable per-item result |
| `error_message` | `TEXT` | Nullable per-child failure |
| `started_at` | `TIMESTAMPTZ` | Nullable |
| `completed_at` | `TIMESTAMPTZ` | Nullable |

## Integrity and indexing

- **Index:** `ix_job_tasks_job_id` on `job_tasks(job_id)` for efficient joins and polling projections.
- **Uniqueness:** `UNIQUE (job_id, index)` (`uq_job_tasks_job_id_index`) prevents duplicate parallel shards for the same job.

## Docker Compose

PostgreSQL runs as the `postgres` service in `docker-compose.yml` (healthcheck + volume). `api` and `worker` consume `DATABASE_URL` pointing at that service on the Compose network.
