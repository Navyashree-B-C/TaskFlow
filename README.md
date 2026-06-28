# TaskFlow

FastAPI-native task docs, enqueue APIs, queue routing, and lifecycle
tracking for Celery applications.

TaskFlow v0.1 is an alpha developer tool. It helps teams make background
tasks understandable and testable without building custom admin screens
around Celery and Redis.

## Why TaskFlow

FastAPI gives HTTP APIs automatic docs. Background tasks usually stay hidden
in worker files, queue config, logs, and Redis state. TaskFlow adds a small
control layer that lets developers answer:

- What background tasks exist?
- What payload does each task accept?
- Which queue does each task use?
- How do I enqueue a task safely?
- Did a task run, fail, or return a result?
- What worker command should I run for each queue?

## Features

- Mountable FastAPI router.
- Dynamic task registry.
- Pydantic input schema validation.
- Optional output schema documentation.
- Celery adapter.
- Redis-backed lifecycle storage.
- Task list/detail APIs.
- Enqueue API by public task name.
- Queue auto-routing from task registration.
- Worker command generation per registered queue.
- Basic task docs page.
- Basic polling dashboard for recent runs.
- Docker Compose example app.

## Installation

For local development from this repository:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Package-only install:

```bash
pip install .
```

For future PyPI publishing, the distribution name is planned as
`taskflow-observer` because `taskflow` is already used on PyPI. The Python
import remains:

```python
from taskflow import TaskFlow
```

## Quickstart

```python
from celery import Celery
from fastapi import FastAPI
from pydantic import BaseModel
from taskflow import TaskFlow


class AddInput(BaseModel):
    a: int
    b: int


class AddOutput(BaseModel):
    result: int


app = FastAPI()
celery_app = Celery(
    "example",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)

taskflow = TaskFlow(
    app=app,
    celery_app=celery_app,
    storage_url="redis://localhost:6379/0",
    mount_path="/taskflow",
    celery_app_path="myapp.celery_app",
)

taskflow.task(
    name="sample_add",
    celery_task_name="tasks.sample_add",
    input_model=AddInput,
    output_model=AddOutput,
    description="Adds two integers.",
    queue="default",
)

taskflow.mount()
```

Celery task:

```python
@celery_app.task(name="tasks.sample_add")
def sample_add(taskflow_task_id: str, a: int, b: int) -> dict[str, int]:
    return {"result": a + b}
```

## Enqueue A Task

```bash
curl -X POST http://localhost:8000/taskflow/api/tasks/sample_add/enqueue \
  -H "Content-Type: application/json" \
  -d '{"payload":{"a":1,"b":2}}'
```

Response:

```json
{
  "run_id": "8b77a2a7-0c2f-4d52-8b44-0d3e43c4ff4f",
  "task_name": "sample_add",
  "status": "QUEUED",
  "created_at": "2026-05-14T10:00:00Z"
}
```

## Lifecycle Tracking

Check one run:

```bash
curl http://localhost:8000/taskflow/api/runs/YOUR_RUN_ID
```

Successful run:

```json
{
  "run_id": "8b77a2a7-0c2f-4d52-8b44-0d3e43c4ff4f",
  "task_name": "sample_add",
  "status": "SUCCESS",
  "created_at": "2026-05-14T10:00:00Z",
  "started_at": "2026-05-14T10:00:01Z",
  "finished_at": "2026-05-14T10:00:02Z",
  "result": {
    "result": 3
  },
  "error": null
}
```

v0.1 statuses:

```text
QUEUED
PROCESSING
SUCCESS
FAILED
```

## Queue Routing

Each task belongs to a queue. If no queue is configured, TaskFlow uses `default`.

```python
taskflow.task(
    name="generate_report",
    celery_task_name="tasks.generate_report",
    input_model=ReportInput,
    queue="reports",
)
```

Clients enqueue by task name only. TaskFlow selects the queue from the registry.

Registered queues:

```bash
curl http://localhost:8000/taskflow/api/queues
```

Example:

```json
[
  {
    "name": "default",
    "tasks": ["sample_add"]
  },
  {
    "name": "reports",
    "tasks": ["generate_report"]
  }
]
```

If no worker is listening to a queue, Celery keeps the task queued. v0.1 does
not inspect workers; use worker commands and Docker logs to verify worker
setup.

## Worker Command Generation

TaskFlow can generate copyable Celery worker commands for registered queues:

```bash
curl http://localhost:8000/taskflow/api/workers/commands
```

Example:

```json
[
  {
    "queue": "default",
    "command": "celery -A examples.fastapi_celery.celery_app worker --loglevel=info -Q default"
  },
  {
    "queue": "reports",
    "command": "celery -A examples.fastapi_celery.celery_app worker --loglevel=info -Q reports"
  }
]
```

## Dashboard And Docs

Task docs:

```text
http://localhost:8000/taskflow/docs
```

Dashboard:

```text
http://localhost:8000/taskflow
```

Screenshots are not checked in yet. Planned screenshot slots:

- Dashboard: `docs/assets/dashboard-placeholder.png`
- Task docs: `docs/assets/docs-placeholder.png`

## Docker Quickstart

Install Docker Desktop or Docker Engine first.

Optional local environment file:

```bash
cp .env.example .env
```

```bash
docker compose up --build
```

Open:

```text
http://localhost:8000/taskflow
http://localhost:8000/taskflow/docs
```

Stop:

```bash
docker compose down
```

Docker Compose starts:

- Redis
- FastAPI API
- Worker for `default`
- Worker for `reports`

## Validated Usage Example

[AI Report Generator](examples/ai_report_generator/) demonstrates TaskFlow
v0.1 with:

- custom `reports` queue routing;
- FastAPI form submission;
- Celery background processing;
- Redis lifecycle tracking;
- TaskFlow dashboard visibility;
- worker command guidance.

## Architecture Overview

```text
FastAPI app
  -> TaskFlow router
  -> task registry
  -> Celery adapter
  -> Redis lifecycle storage
  -> Celery workers
```

TaskFlow owns public `run_id` lifecycle tracking. Celery task IDs remain internal correlation/debugging data.

## Current Limitations

v0.1 intentionally does not include:

- worker inspect APIs;
- active/reserved/stats endpoints;
- retry/cancel;
- auth/RBAC;
- Postgres storage;
- filtering and pagination;
- traceback capture;
- Server-Sent Events;
- advanced dashboards;
- metrics or tracing.

## Roadmap Summary

- v0.1: package MVP, task docs, enqueue, Redis lifecycle, queue routing, worker commands.
- v0.2: lifecycle depth, progress, timeline, traceback, retry.
- v0.3: production controls, auth hooks, redaction, retention.
- v0.4: live updates.
- v0.5: worker and queue visibility.
- v1.0: stable public API and publishing readiness.

## Development Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Run tests:

```bash
make test
```

Run example locally:

```bash
make example-api
make example-worker
make example-worker-reports
```

## Release Status

Current version:

```text
0.1.0-alpha
```

The package is ready for alpha users and local experimentation. Public APIs may change before v1.0.
