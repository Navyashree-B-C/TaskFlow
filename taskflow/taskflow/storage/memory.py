from __future__ import annotations

from ..lifecycle.models import TaskRun, TaskRunStatus, utc_now
from ..lifecycle.transitions import can_transition


class InMemoryStorage:
    def __init__(self) -> None:
        self._runs: dict[str, TaskRun] = {}

    def create_run(self, run: TaskRun) -> None:
        self._runs[run.run_id] = run

    def get_run(self, run_id: str) -> TaskRun | None:
        return self._runs.get(run_id)

    def list_runs(self, limit: int = 50) -> list[TaskRun]:
        runs = sorted(self._runs.values(), key=lambda run: run.created_at, reverse=True)
        return runs[:limit]

    def set_celery_task_id(self, run_id: str, celery_task_id: str) -> None:
        run = self._runs.get(run_id)
        if run is None:
            return
        run.celery_task_id = celery_task_id

    def mark_processing(self, run_id: str) -> None:
        run = self._runs.get(run_id)
        if run is None:
            return
        if not can_transition(run.status, TaskRunStatus.PROCESSING):
            return
        run.status = TaskRunStatus.PROCESSING
        run.started_at = run.started_at or utc_now()
        run.error = None

    def mark_success(self, run_id: str, result: object) -> None:
        run = self._runs.get(run_id)
        if run is None:
            return
        if not can_transition(run.status, TaskRunStatus.SUCCESS):
            return
        run.status = TaskRunStatus.SUCCESS
        run.result = result
        run.error = None
        run.finished_at = utc_now()

    def mark_failed(self, run_id: str, error: str) -> None:
        run = self._runs.get(run_id)
        if run is None:
            return
        if not can_transition(run.status, TaskRunStatus.FAILED):
            return
        run.status = TaskRunStatus.FAILED
        run.error = error
        run.finished_at = utc_now()
