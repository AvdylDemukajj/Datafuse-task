from __future__ import annotations

import logging
import uuid

from celery import chord, group

logger = logging.getLogger(__name__)

from app.celery_app import celery_app
from app.db import SessionLocal
from app.repositories.job_repository import JobRepository
from app.tasks.aggregate import aggregate_results
from app.tasks.compute import compute_value


@celery_app.task(name="app.tasks.dispatch.dispatch_job")
def dispatch_job(job_id: str) -> None:
    try:
        jid = uuid.UUID(job_id)
    except ValueError:
        logger.warning("dispatch_job: invalid job_id %r", job_id)
        return

    session = SessionLocal()
    try:
        repo = JobRepository(session)
        job = repo.get_job_with_tasks(jid)
        if job is None:
            return
        repo.mark_job_running(jid)
        session.commit()

        task_rows = repo.list_tasks_for_job_ordered(jid)
        header = group(
            compute_value.s(
                job_id,
                str(t.id),
                t.index,
                int(job.numbers[t.index]),
                job.operation,
            )
            for t in task_rows
        )
        chord(header, aggregate_results.s(job_id=job_id)).apply_async()
    except Exception as exc:  # noqa: BLE001
        session.rollback()
        try:
            repo = JobRepository(session)
            repo.mark_job_failed(job_id=jid, error_message=str(exc))
            session.commit()
        except Exception:
            session.rollback()
        raise
    finally:
        session.close()
