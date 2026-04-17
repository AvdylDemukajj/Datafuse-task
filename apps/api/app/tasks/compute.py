from __future__ import annotations

import uuid

from app.celery_app import celery_app
from app.db import SessionLocal
from app.repositories.job_repository import JobRepository


@celery_app.task(bind=True, name="app.tasks.compute.compute_value")
def compute_value(
    self,
    job_id: str,
    task_db_id: str,
    index: int,
    number: int,
    operation: str,
) -> int:
    _ = index
    session = SessionLocal()
    try:
        repo = JobRepository(session)
        jid = uuid.UUID(job_id)
        job = repo.get_job_with_tasks(jid)
        if job is None or job.status == "failed":
            # Another parallel task already failed the job; return without raising (chord must complete).
            return 0

        tid = uuid.UUID(task_db_id)
        repo.mark_task_running(task_db_id=tid, celery_task_id=self.request.id)
        session.commit()
        try:
            if operation == "square":
                result = number * number
            elif operation == "double":
                result = number * 2
            else:
                raise ValueError(f"Unknown operation: {operation}")
            repo.mark_task_succeeded(task_db_id=tid, output=result)
            session.commit()
        except Exception as exc:  # noqa: BLE001
            session.rollback()
            repo = JobRepository(session)
            repo.mark_task_failed(task_db_id=tid, error_message=str(exc))
            session.commit()
            # Do not re-raise: chord must finish so aggregate_results can close out the job in DB.
            return 0
        return result
    finally:
        session.close()
