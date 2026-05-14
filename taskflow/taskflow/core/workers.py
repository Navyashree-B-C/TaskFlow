from __future__ import annotations

from pydantic import BaseModel


class QueueSummary(BaseModel):
    name: str
    tasks: list[str]


class WorkerCommand(BaseModel):
    queue: str
    command: str


def build_worker_commands(celery_app_path: str | None, queues: list[str]) -> list[WorkerCommand]:
    if not celery_app_path:
        return []
    return [
        WorkerCommand(
            queue=queue,
            command=f"celery -A {celery_app_path} worker --loglevel=info -Q {queue}",
        )
        for queue in queues
    ]
