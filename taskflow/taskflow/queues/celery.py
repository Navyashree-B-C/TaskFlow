from __future__ import annotations

from celery import Celery

from ..core.registry import TaskDefinition


class CeleryAdapter:
    def __init__(self, celery_app: Celery) -> None:
        self._celery_app = celery_app

    def enqueue(self, definition: TaskDefinition, run_id: str, payload: dict) -> str:
        kwargs = {**payload, "taskflow_task_id": run_id}
        async_result = self._celery_app.send_task(
            definition.celery_task_name,
            kwargs=kwargs,
            queue=definition.queue,
        )
        return str(async_result.id)
