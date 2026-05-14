from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TaskRunStatus(StrEnum):
    QUEUED = "QUEUED"
    PROCESSING = "PROCESSING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class TaskRun(BaseModel):
    run_id: str
    task_name: str
    status: TaskRunStatus
    created_at: datetime = Field(default_factory=utc_now)
    started_at: datetime | None = None
    finished_at: datetime | None = None
    result: Any | None = None
    error: str | None = None
    celery_task_id: str | None = None


class TaskRunPublic(BaseModel):
    run_id: str
    task_name: str
    status: TaskRunStatus
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    result: Any | None = None
    error: str | None = None


class EnqueueTaskRequest(BaseModel):
    payload: dict[str, Any] = Field(default_factory=dict)


class EnqueueTaskResponse(BaseModel):
    run_id: str
    task_name: str
    status: TaskRunStatus
    created_at: datetime


def to_public_run(run: TaskRun) -> TaskRunPublic:
    return TaskRunPublic(
        run_id=run.run_id,
        task_name=run.task_name,
        status=run.status,
        created_at=run.created_at,
        started_at=run.started_at,
        finished_at=run.finished_at,
        result=run.result,
        error=run.error,
    )
