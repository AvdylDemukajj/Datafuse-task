from __future__ import annotations

import uuid
from typing import Any

from app.celery_app import celery_app
from app.db import SessionLocal
from app.repositories.job_repository import JobRepository


@celery_app.task(name="app.tasks.aggregate.aggregate_results")
def aggregate_results(results: list[Any] | None, job_id: str) -> dict[str, Any]:
    session = SessionLocal()
    try:
        repo = JobRepository(session)
        jid = uuid.UUID(job_id)
        job = repo.get_job_with_tasks(jid)
        if job is None:
            return {"ok": False, "reason": "job_not_found"}
        if job.status == "failed":
            return {"ok": False, "reason": "job_already_failed"}
        try:
            items = [int(x) for x in (results or [])]
        except (TypeError, ValueError):
            repo.mark_job_failed(job_id=jid, error_message="aggregate_invalid_task_results")
            session.commit()
            return {"ok": False, "reason": "invalid_task_results"}
        payload = {"items": items, "sum": sum(items)}
        repo.mark_job_succeeded(job_id=jid, result=payload)
        session.commit()
        return {"ok": True, "result": payload}
    finally:
        session.close()
