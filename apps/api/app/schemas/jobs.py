from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CreateJobRequest(BaseModel):
    numbers: list[int] = Field(min_length=1, max_length=50)
    operation: Literal["square", "double"]


class ProgressModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    total: int
    completed: int


class ResultModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[int]
    aggregate_sum: int = Field(alias="sum")


class TaskInfo(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    task_id: str = Field(alias="taskId")
    index: int
    status: str
    output: int | None = None
    error: str | None = None


class JobStatusResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    job_id: uuid.UUID = Field(alias="jobId")
    status: Literal["queued", "running", "succeeded", "failed"]
    submitted_at: datetime = Field(alias="submittedAt")
    started_at: datetime | None = Field(default=None, alias="startedAt")
    completed_at: datetime | None = Field(default=None, alias="completedAt")
    progress: ProgressModel
    result: ResultModel | None = None
    error: str | None = None
    tasks: list[TaskInfo] = Field(default_factory=list)
