from __future__ import annotations

import uuid
from typing import Literal, cast

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.job_repository import JobRepository
from app.schemas.jobs import CreateJobRequest, JobStatusResponse, ProgressModel, ResultModel, TaskInfo


class JobService:
    def __init__(self, session: Session) -> None:
        self._session = session

    def submit_job(self, payload: CreateJobRequest) -> uuid.UUID:
        repo = JobRepository(self._session)
        job = repo.create_job(numbers=list(payload.numbers), operation=payload.operation)
        self._session.commit()
        self._session.refresh(job)

        from app.tasks.dispatch import dispatch_job

        dispatch_job.delay(str(job.job_id))
        return job.job_id

    def get_job_status(self, job_id: uuid.UUID) -> JobStatusResponse:
        repo = JobRepository(self._session)
        job = repo.get_job_with_tasks(job_id)
        if job is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

        result_model: ResultModel | None = None
        if job.result is not None:
            result_model = ResultModel.model_validate(job.result)

        tasks = [
            TaskInfo(
                task_id=t.celery_task_id or str(t.id),
                index=t.index,
                status=t.status,
                output=t.output,
                error=t.error_message,
            )
            for t in job.tasks
        ]

        return JobStatusResponse(
            job_id=job.job_id,
            status=cast(Literal["queued", "running", "succeeded", "failed"], job.status),
            submitted_at=job.submitted_at,
            started_at=job.started_at,
            completed_at=job.completed_at,
            progress=ProgressModel(total=job.progress_total, completed=job.progress_completed),
            result=result_model,
            error=job.error_message,
            tasks=tasks,
        )
