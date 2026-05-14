from __future__ import annotations

import json

import redis

from ..lifecycle.models import TaskRun, TaskRunStatus, utc_now
from ..lifecycle.transitions import can_transition


class RedisStorage:
    def __init__(self, redis_url: str, key_prefix: str = "taskflow") -> None:
        self._redis = redis.Redis.from_url(redis_url, decode_responses=True)
        self._key_prefix = key_prefix.rstrip(":")

    def create_run(self, run: TaskRun) -> None:
        self._redis.set(self._run_key(run.run_id), run.model_dump_json())
        self._redis.zadd(self._runs_key(), {run.run_id: run.created_at.timestamp()})

    def get_run(self, run_id: str) -> TaskRun | None:
        data = self._get_raw(run_id)
        if data is None:
            return None
        return TaskRun.model_validate(data)

    def list_runs(self, limit: int = 50) -> list[TaskRun]:
        run_ids = self._redis.zrevrange(self._runs_key(), 0, max(limit - 1, 0))
        runs = [self.get_run(str(run_id)) for run_id in run_ids]
        return [run for run in runs if run is not None]

    def set_celery_task_id(self, run_id: str, celery_task_id: str) -> None:
        self._patch(run_id, celery_task_id=celery_task_id)

    def mark_processing(self, run_id: str) -> None:
        existing = self.get_run(run_id)
        if existing is None:
            return
        if not can_transition(existing.status, TaskRunStatus.PROCESSING):
            return
        self._patch(
            run_id,
            status=TaskRunStatus.PROCESSING.value,
            started_at=(existing.started_at or utc_now()).isoformat(),
            error=None,
        )

    def mark_success(self, run_id: str, result: object) -> None:
        existing = self.get_run(run_id)
        if existing is None:
            return
        if not can_transition(existing.status, TaskRunStatus.SUCCESS):
            return
        self._patch(
            run_id,
            status=TaskRunStatus.SUCCESS.value,
            result=result,
            error=None,
            finished_at=utc_now().isoformat(),
        )

    def mark_failed(self, run_id: str, error: str) -> None:
        existing = self.get_run(run_id)
        if existing is None:
            return
        if not can_transition(existing.status, TaskRunStatus.FAILED):
            return
        self._patch(
            run_id,
            status=TaskRunStatus.FAILED.value,
            error=error,
            finished_at=utc_now().isoformat(),
        )

    def _run_key(self, run_id: str) -> str:
        return f"{self._key_prefix}:run:{run_id}"

    def _runs_key(self) -> str:
        return f"{self._key_prefix}:runs"

    def _get_raw(self, run_id: str) -> dict | None:
        raw = self._redis.get(self._run_key(run_id))
        if raw is None:
            return None
        return json.loads(raw)

    def _patch(self, run_id: str, **updates: object) -> None:
        data = self._get_raw(run_id)
        if data is None:
            return
        data.update(updates)
        self._redis.set(self._run_key(run_id), json.dumps(data, default=str))
