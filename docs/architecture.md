# Architecture

TaskFlow is a FastAPI-native package for documenting, enqueueing, routing, and tracking Celery background tasks.

## Components

```text
FastAPI app
  -> TaskFlow router
  -> task registry
  -> Celery adapter
  -> Redis lifecycle storage
  -> Celery workers
```

## Boundaries

- `core`: public `TaskFlow` object, task registry, worker command helpers.
- `api`: FastAPI routes and simple dashboard/docs pages.
- `lifecycle`: run models, statuses, transitions, Celery signal handlers.
- `queues`: queue adapter protocol and Celery implementation.
- `storage`: storage protocol, Redis backend, in-memory test backend.

API routes should not call Redis or Celery directly. They should use the registry, storage interface, and queue adapter.

## Public Identity

TaskFlow owns the public `run_id`.

Celery task IDs are stored only for internal correlation and debugging.

## v0.1 Runtime Flow

1. Developer registers a task with Pydantic input model and queue.
2. Client enqueues by public task name.
3. TaskFlow validates payload and creates a `QUEUED` run.
4. TaskFlow sends the Celery task to the registered queue.
5. Celery worker runs the task.
6. Celery signals update lifecycle state in Redis.
7. Client polls run APIs or views the dashboard.
