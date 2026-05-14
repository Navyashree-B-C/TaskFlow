# AGENTS.md

Guidance for coding agents and contributors working in this repository.

## Project Summary

TaskFlow is a FastAPI-native package for documenting, enqueueing, and observing background tasks.

Product direction:

```text
Swagger UI for background tasks
```

The MVP focuses on FastAPI + Celery + Redis:

- FastAPI mounts TaskFlow routes and dashboard pages.
- Celery executes registered background tasks.
- Redis stores TaskFlow-owned lifecycle records shared by API and worker processes.
- Pydantic models define task input/output schemas.

TaskFlow owns public run identity. Do not expose Celery task IDs as the primary API contract.

## Current Layout

```text
taskflow/
  README.md
  __init__.py
  taskflow/
    __init__.py
    py.typed
    api/
      router.py
    core/
      app.py
      registry.py
    lifecycle/
      models.py
      signals.py
      transitions.py
    queues/
      base.py
      celery.py
    storage/
      base.py
      memory.py
      redis.py

examples/
  fastapi_celery/
    README.md
    celery_app.py
    config.py
    main.py
    tasks.py

tests/
  test_taskflow_api.py
  test_taskflow_lifecycle.py
  test_taskflow_registry.py
```

## Common Commands

Run tests:

```bash
make test
```

Equivalent:

```bash
python -m pytest
```

Install locally:

```bash
make install-dev
```

Run the full example stack with Docker:

```bash
docker compose up --build
```

Stop the stack:

```bash
docker compose down
```

Run example API locally:

```bash
make example-api
```

Run example worker locally:

```bash
make example-worker
```

## Public MVP Routes

When mounted at `/taskflow`, the package currently exposes:

```text
GET  /taskflow
GET  /taskflow/docs
GET  /taskflow/api/health
GET  /taskflow/api/tasks
GET  /taskflow/api/tasks/{task_name}
POST /taskflow/api/tasks/{task_name}/enqueue
GET  /taskflow/api/runs
GET  /taskflow/api/runs/{run_id}
```

`/taskflow/docs` is task documentation: registered task definitions and schemas.

`/taskflow` and `/taskflow/api/runs` show task run history.

## Architecture Rules

Respect these boundaries:

- `core`: public `TaskFlow` object, registry, shared package configuration, exceptions, schemas.
- `api`: FastAPI routes and response shaping.
- `lifecycle`: lifecycle models, statuses, transitions, signal handling, progress later.
- `queues`: queue adapter interfaces and implementations. Celery-specific code belongs here.
- `storage`: storage interfaces and implementations. Redis-specific code belongs here.
- `examples`: runnable integrations, not package internals.
- `tests`: unit/API tests.

Preferred dependency direction:

```text
api -> core/registry/storage/queue interfaces
queue signals -> lifecycle/storage
dashboard -> TaskFlow API
```

Avoid:

```text
api -> Redis directly
api -> Celery directly
dashboard -> Redis directly
```

## Identity And Lifecycle Rules

TaskFlow public APIs use `run_id`.

Celery task IDs are internal correlation/debugging data only.

Current lifecycle statuses:

```text
QUEUED
PROCESSING
SUCCESS
FAILED
```

Terminal states:

```text
SUCCESS
FAILED
```

Once a run reaches a terminal state, later worker/signal updates must not overwrite it.

When enqueueing:

1. Validate the task name against the registry.
2. Validate request payload against the registered Pydantic input model.
3. Create a TaskFlow `run_id`.
4. Store a `QUEUED` lifecycle record.
5. Submit the task through the queue adapter.
6. Store the Celery task ID internally.
7. Worker signals update `PROCESSING`, `SUCCESS`, or `FAILED`.

## API Contract Rules

Use stable JSON response models for public APIs.

Enqueue response shape:

```json
{
  "run_id": "uuid",
  "task_name": "sample_add",
  "status": "QUEUED",
  "created_at": "2026-05-09T00:00:00Z"
}
```

Run response shape:

```json
{
  "run_id": "uuid",
  "task_name": "sample_add",
  "status": "SUCCESS",
  "created_at": "2026-05-09T00:00:00Z",
  "started_at": "2026-05-09T00:00:01Z",
  "finished_at": "2026-05-09T00:00:02Z",
  "result": {},
  "error": null
}
```

Task definition response shape:

```json
{
  "name": "sample_add",
  "description": "Adds two integers.",
  "queue": null,
  "tags": ["example", "math"],
  "input_schema": {},
  "output_schema": {},
  "examples": []
}
```

Expected error behavior:

- Unknown task: `404`
- Unknown run: `404`
- Invalid payload: `422`
- Queue/storage unavailable during enqueue: `503`

## Testing Expectations

Before finishing code changes, run:

```bash
make test
```

Add or update tests when changing:

- task registration behavior;
- schema generation;
- payload validation;
- API routes;
- lifecycle transitions;
- terminal state protection;
- queue adapter behavior;
- storage serialization or listing;
- dashboard/docs rendering.

Use `InMemoryStorage` and fake queue adapters for fast API tests.

Redis/Celery integration tests are desired but not yet required for every change.

## Docker Expectations

Docker Compose is the preferred way to run the full MVP stack locally.

Services:

- `redis`
- `api`
- `worker`

The example app uses:

```text
REDIS_URL=redis://redis:6379/0
```

Do not assume localhost Redis inside containers.

## Security And Reliability Direction

Security features are not fully implemented yet, but design future work around:

- auth dependency hooks;
- read-only/read-write modes;
- payload/result redaction;
- idempotency keys;
- retention policies;
- stale task detection;
- structured logs with `run_id`, `task_name`, and Celery task ID when available.

Avoid logging secrets. Future redaction defaults should include fields like:

```text
password
secret
token
api_key
authorization
cookie
access_token
refresh_token
```

## Scope Guidance

For the MVP, prioritize:

1. Package usability.
2. Task registry and schemas.
3. Enqueue and run status APIs.
4. Celery adapter.
5. Redis storage.
6. Basic dashboard/docs.
7. Example app.
8. Tests.

Defer unless explicitly requested:

- Postgres storage;
- non-Celery queues;
- RBAC;
- Server-Sent Events/WebSockets;
- worker analytics;
- retry/cancel APIs;
- advanced dashboard design;
- long-term retention.

## Code Style

- Keep code typed and compatible with Python 3.10+.
- Prefer Pydantic models for public API/request/response data.
- Keep Celery-specific behavior behind queue adapter or lifecycle signal modules.
- Keep Redis-specific behavior behind storage modules.
- Keep examples copyable and simple.
- Do not reintroduce the old demo app under `taskflow/app`.
- Do not put generated caches or virtualenv files into commits.

## Important Docs

Read these before large changes:

- `docs/architecture.md`
- `docs/release-roadmap.md`
- `docs/v0.1-execution-plan.md`
- `docs/release-checklist.md`
