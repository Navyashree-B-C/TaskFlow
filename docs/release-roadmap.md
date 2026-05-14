# Release Roadmap

This roadmap is the source of truth for staged release scope.

## v0.1.0: Package MVP

Goal: prove TaskFlow can be installed and mounted in another FastAPI + Celery app.

Scope:

- `TaskFlow` main class.
- Mountable FastAPI router.
- Celery adapter.
- Redis storage backend.
- Dynamic task registry.
- Pydantic input schema support.
- Task list and detail endpoints.
- Enqueue endpoint.
- Queue auto-routing from registered task queue.
- Worker command generation endpoint.
- Basic lifecycle states: `QUEUED`, `PROCESSING`, `SUCCESS`, `FAILED`.
- Basic task docs endpoint.
- Basic dashboard with polling.
- Package metadata with `pyproject.toml`.
- Example application.
- Initial unit and API tests.

Non-goals:

- Postgres backend.
- Multi-queue engines.
- RBAC.
- WebSocket/SSE support.
- Worker inspect APIs.
- Advanced worker analytics.

## v0.2.0: Lifecycle Depth

- Progress API.
- Lifecycle events.
- Task timeline.
- Traceback capture.
- Duration calculation.
- Retry support.
- Terminal state protection depth.
- Filtering and pagination for run list.

## v0.3.0: Production Controls

- Auth dependency hook.
- Read-only mode.
- Payload/result redaction.
- Retention policy.
- Idempotency keys.
- Audit events for retry/cancel.

## v0.4.0: Live Updates

- Server-Sent Events.
- Redis Pub/Sub or stream-backed event publisher.
- Live dashboard updates.
- Event replay for run detail pages.

## v0.5.0: Worker And Queue Visibility

- Worker endpoints.
- Queue endpoints with runtime visibility.
- Active/reserved/scheduled task views.
- Queue backlog metrics.
- Stale worker warnings.

## v0.6.0: Durable Storage

- Postgres storage backend.
- Migrations.
- Cleanup jobs.
- Indexed run search.
- Storage backend test suite.

## v1.0.0: Stable Public Release

- Stable public Python API.
- Stable JSON API.
- Stable storage interface.
- Complete docs.
- Security guide.
- Migration guide.
- CI quality gates.
- Published package.
