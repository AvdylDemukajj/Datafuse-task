# Data model

## `jobs`

- `job_id` (UUID, PK)
- `numbers` (JSONB): input list of integers
- `operation` (string): `square` or `double`
- `status` (string): `queued`, `running`, `succeeded`, `failed`
- `progress_total` / `progress_completed` (integers)
- `submitted_at`, `started_at`, `completed_at` (timestamps)
- `error_message` (text, nullable)
- `result` (JSONB, nullable): `{ "items": number[], "sum": number }`

## `job_tasks`

- `id` (UUID, PK)
- `job_id` (UUID, FK → `jobs.job_id`, cascade delete)
- `index` (integer): stable ordering for fan-out units
- `celery_task_id` (string, nullable)
- `status` (string)
- `output` (integer, nullable)
- `error_message` (text, nullable)
- `started_at`, `completed_at` (timestamps, nullable)

## Constraints

- **Unique:** `(job_id, index)` must be unique so each parallel shard is defined exactly once per job.
- **Index:** `job_tasks(job_id)` supports fast reads while polling job status.

For the full column-level schema plan (table layouts + Compose notes), see [postgresql-schema.md](postgresql-schema.md).
