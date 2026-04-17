from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.jobs import CreateJobRequest
from app.services.job_service import JobService

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])


def get_service(session: Session = Depends(get_db)) -> JobService:
    return JobService(session)


@router.post("", status_code=status.HTTP_202_ACCEPTED)
def create_job(
    payload: CreateJobRequest,
    service: JobService = Depends(get_service),
) -> JSONResponse:
    job_id = service.submit_job(payload)
    return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content={"jobId": str(job_id)})


@router.get("/{job_id}")
def get_job(job_id: uuid.UUID, service: JobService = Depends(get_service)) -> JSONResponse:
    response = service.get_job_status(job_id)
    return JSONResponse(content=response.model_dump(mode="json", by_alias=True))
