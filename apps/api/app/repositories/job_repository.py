from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.orm import Session, selectinload

from app.models.job import Job
from app.models.job_task import JobTask


class JobRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create_job(self, *, numbers: list[int], operation: str) -> Job:
        job = Job(
            status="queued",
            numbers=numbers,
            operation=operation,
            progress_total=len(numbers),
            progress_completed=0,
        )
        self._session.add(job)
        self._session.flush()
        for idx in range(len(numbers)):
            self._session.add(
                JobTask(
                    job_id=job.job_id,
                    index=idx,
                    status="queued",
                )
            )
        self._session.flush()
        return job

    def get_job_with_tasks(self, job_id: uuid.UUID) -> Job | None:
        stmt = (
            select(Job)
            .options(selectinload(Job.tasks))
            .where(Job.job_id == job_id)
        )
        job = self._session.scalar(stmt)
        if job is not None and job.tasks:
            job.tasks.sort(key=lambda t: t.index)
        return job

    def mark_job_running(self, job_id: uuid.UUID) -> None:
        job = self._session.get(Job, job_id)
        if job is None:
            return
        job.status = "running"
        job.started_at = datetime.now(UTC)

    def mark_task_running(self, *, task_db_id: uuid.UUID, celery_task_id: str | None) -> None:
        task = self._session.get(JobTask, task_db_id)
        if task is None:
            return
        job = self._session.get(Job, task.job_id)
        if job is not None and job.status == "failed":
            return
        task.status = "running"
        task.started_at = datetime.now(UTC)
        task.celery_task_id = celery_task_id

    def mark_task_succeeded(self, *, task_db_id: uuid.UUID, output: int) -> None:
        task = self._session.get(JobTask, task_db_id)
        if task is None:
            return
        job = self._session.get(Job, task.job_id)
        if job is not None and job.status == "failed":
            return
        now = datetime.now(UTC)
        task.status = "succeeded"
        task.output = output
        task.completed_at = now
        task.error_message = None
        if job is not None:
            # Rritje atomike në DB — shmang "lost update" kur detyrat paralele lexojnë të njëjtin vlerë fillestare.
            self._session.execute(
                update(Job)
                .where(Job.job_id == task.job_id)
                .values(progress_completed=Job.progress_completed + 1),
            )

    def mark_task_failed(self, *, task_db_id: uuid.UUID, error_message: str) -> None:
        task = self._session.get(JobTask, task_db_id)
        if task is None:
            return
        now = datetime.now(UTC)
        task.status = "failed"
        task.completed_at = now
        task.error_message = error_message
        job = self._session.get(Job, task.job_id)
        if job is not None:
            job.status = "failed"
            job.error_message = error_message
            job.completed_at = now

    def mark_job_succeeded(self, *, job_id: uuid.UUID, result: dict[str, Any]) -> None:
        job = self._session.get(Job, job_id)
        if job is None:
            return
        job.status = "succeeded"
        job.result = result
        job.completed_at = datetime.now(UTC)
        job.error_message = None

    def mark_job_failed(self, *, job_id: uuid.UUID, error_message: str) -> None:
        job = self._session.get(Job, job_id)
        if job is None:
            return
        job.status = "failed"
        job.error_message = error_message
        job.completed_at = datetime.now(UTC)

    def list_tasks_for_job_ordered(self, job_id: uuid.UUID) -> list[JobTask]:
        stmt = select(JobTask).where(JobTask.job_id == job_id).order_by(JobTask.index)
        return list(self._session.scalars(stmt).all())
