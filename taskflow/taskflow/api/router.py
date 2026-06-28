from __future__ import annotations

import html
import json
import uuid

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import ValidationError

from ..core.registry import TaskRegistry, to_public_definition
from ..core.registry import TaskDefinitionPublic
from ..core.workers import QueueSummary, WorkerCommand, build_worker_commands
from ..lifecycle.models import (
    EnqueueTaskRequest,
    EnqueueTaskResponse,
    TaskRun,
    TaskRunPublic,
    TaskRunStatus,
    to_public_run,
)
from ..queues.base import QueueAdapter
from ..storage.base import StorageBackend


def create_api_router(
    registry: TaskRegistry,
    storage: StorageBackend,
    queue: QueueAdapter,
    celery_app_path: str | None = None,
) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["TaskFlow"])

    @router.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @router.get("/tasks", response_model=list[TaskDefinitionPublic])
    def list_tasks() -> list[TaskDefinitionPublic]:
        return [to_public_definition(definition) for definition in registry.list()]

    @router.get("/tasks/{task_name}", response_model=TaskDefinitionPublic)
    def get_task(task_name: str) -> TaskDefinitionPublic:
        definition = registry.get(task_name)
        if definition is None:
            raise HTTPException(status_code=404, detail="Unknown task_name")
        return to_public_definition(definition)

    @router.get("/queues", response_model=list[QueueSummary])
    def list_queues() -> list[QueueSummary]:
        grouped = registry.tasks_by_queue()
        return [QueueSummary(name=name, tasks=tasks) for name, tasks in grouped.items()]

    @router.get("/workers/commands", response_model=list[WorkerCommand])
    def list_worker_commands() -> list[WorkerCommand]:
        return build_worker_commands(celery_app_path, registry.queues())

    @router.post("/tasks/{task_name}/enqueue", response_model=EnqueueTaskResponse, status_code=202)
    def enqueue_task(task_name: str, request: EnqueueTaskRequest) -> EnqueueTaskResponse:
        definition = registry.get(task_name)
        if definition is None:
            raise HTTPException(status_code=404, detail="Unknown task_name")

        try:
            payload_model = definition.input_model.model_validate(request.payload)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors()) from exc
        payload = payload_model.model_dump()
        run = TaskRun(
            run_id=str(uuid.uuid4()),
            task_name=definition.name,
            status=TaskRunStatus.QUEUED,
        )
        storage.create_run(run)

        try:
            celery_task_id = queue.enqueue(definition, run.run_id, payload)
            storage.set_celery_task_id(run.run_id, celery_task_id)
        except Exception as exc:
            storage.mark_failed(run.run_id, f"enqueue failed: {exc!s}")
            raise HTTPException(status_code=503, detail="Task queue unavailable") from exc

        current = storage.get_run(run.run_id) or run
        return EnqueueTaskResponse(
            run_id=current.run_id,
            task_name=current.task_name,
            status=current.status,
            created_at=current.created_at,
        )

    @router.get("/runs", response_model=list[TaskRunPublic])
    def list_runs(limit: int = Query(default=50, ge=1, le=200)) -> list[TaskRunPublic]:
        return [to_public_run(run) for run in storage.list_runs(limit=limit)]

    @router.get("/runs/{run_id}", response_model=TaskRunPublic)
    def get_run(run_id: str) -> TaskRunPublic:
        run = storage.get_run(run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="Unknown run_id")
        return to_public_run(run)

    return router


def create_dashboard_router(registry: TaskRegistry, mount_path: str = "/taskflow") -> APIRouter:
    router = APIRouter(tags=["TaskFlow Dashboard"])
    normalized_mount = mount_path.rstrip("/") or "/taskflow"
    if not normalized_mount.startswith("/"):
        normalized_mount = f"/{normalized_mount}"
    runs_api_url = f"{normalized_mount}/api/runs?limit=25"

    @router.get("", response_class=HTMLResponse, include_in_schema=False)
    @router.get("/", response_class=HTMLResponse, include_in_schema=False)
    def dashboard() -> HTMLResponse:
        task_items = "\n".join(
            f"<li><strong>{html.escape(task.name)}</strong>"
            f"<span>{html.escape(task.description or '')}</span></li>"
            for task in registry.list()
        )
        if not task_items:
            task_items = "<li><strong>No tasks registered</strong><span></span></li>"

        page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TaskFlow</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 0; color: #17202a; background: #f7f8fa; }}
    main {{ max-width: 1040px; margin: 0 auto; padding: 32px 20px; }}
    h1 {{ font-size: 28px; margin: 0 0 24px; }}
    h2 {{ font-size: 18px; margin: 28px 0 12px; }}
    ul {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }}
    li {{ background: #fff; border: 1px solid #d9dee7; border-radius: 8px; padding: 12px 14px; display: flex; justify-content: space-between; gap: 16px; }}
    span {{ color: #667085; }}
    table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #d9dee7; border-radius: 8px; overflow: hidden; }}
    th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #edf0f5; font-size: 14px; }}
    th {{ background: #eef2f7; }}
  </style>
</head>
<body>
  <main>
    <h1>TaskFlow</h1>
    <h2>Tasks</h2>
    <ul>{task_items}</ul>
    <h2>Recent Runs</h2>
    <table>
      <thead><tr><th>Run</th><th>Task</th><th>Status</th><th>Created</th></tr></thead>
      <tbody id="runs"><tr><td colspan="4">Loading runs...</td></tr></tbody>
    </table>
  </main>
  <script>
    async function loadRuns() {{
      const response = await fetch('{runs_api_url}');
      const runs = await response.json();
      const body = document.getElementById('runs');
      body.innerHTML = runs.length ? runs.map(run => `
        <tr>
          <td>${{run.run_id}}</td>
          <td>${{run.task_name}}</td>
          <td>${{run.status}}</td>
          <td>${{run.created_at}}</td>
        </tr>
      `).join('') : '<tr><td colspan="4">No runs yet</td></tr>';
    }}
    loadRuns();
    setInterval(loadRuns, 3000);
  </script>
</body>
</html>"""
        return HTMLResponse(page)

    @router.get("/docs", response_class=HTMLResponse, include_in_schema=False)
    def task_docs() -> HTMLResponse:
        sections = []
        for task in registry.list():
            input_schema = json.dumps(task.input_schema(), indent=2)
            output_schema = json.dumps(task.output_schema() or {}, indent=2)
            sections.append(
                f"""<section>
  <h2>{html.escape(task.name)}</h2>
  <p>{html.escape(task.description or "")}</p>
  <dl>
    <dt>Celery task</dt><dd>{html.escape(task.celery_task_name)}</dd>
    <dt>Queue</dt><dd>{html.escape(task.queue or "default")}</dd>
    <dt>Tags</dt><dd>{html.escape(", ".join(task.tags) or "none")}</dd>
  </dl>
  <h3>Input Schema</h3>
  <pre>{html.escape(input_schema)}</pre>
  <h3>Output Schema</h3>
  <pre>{html.escape(output_schema)}</pre>
</section>"""
            )
        body = "\n".join(sections) or "<p>No tasks registered.</p>"
        page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TaskFlow Docs</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 0; color: #17202a; background: #f7f8fa; }}
    main {{ max-width: 960px; margin: 0 auto; padding: 32px 20px; }}
    h1 {{ font-size: 28px; margin: 0 0 24px; }}
    section {{ background: #fff; border: 1px solid #d9dee7; border-radius: 8px; padding: 18px; margin-bottom: 16px; }}
    h2 {{ font-size: 20px; margin: 0 0 8px; }}
    h3 {{ font-size: 14px; margin: 18px 0 8px; }}
    p, dd {{ color: #667085; }}
    dl {{ display: grid; grid-template-columns: 120px 1fr; gap: 8px 12px; }}
    dt {{ font-weight: 600; }}
    dd {{ margin: 0; }}
    pre {{ background: #101828; color: #f9fafb; border-radius: 8px; padding: 12px; overflow: auto; font-size: 13px; }}
  </style>
</head>
<body>
  <main>
    <h1>TaskFlow Docs</h1>
    {body}
  </main>
</body>
</html>"""
        return HTMLResponse(page)

    return router
