# AI Report Generator

A clean TaskFlow v0.1 usage app that proves a real background-job workflow:
FastAPI form submission, Celery processing, Redis lifecycle tracking, custom
queue routing, and TaskFlow dashboard/API visibility.

No external AI APIs are called. Reports are deterministic and generated
locally so the example is safe to run anywhere.

## What This Demonstrates

- TaskFlow mounted into FastAPI at `/taskflow`.
- Task registration with Pydantic input/output schemas.
- Public enqueue flow by task name.
- Custom `reports` queue routing.
- Redis-backed lifecycle state.
- TaskFlow dashboard and task docs.
- Worker command generation.
- Docker-based local setup.

## Run With Docker Compose

From this example directory:

```bash
cd examples/ai_report_generator
docker compose up --build
```

Open:

```text
http://localhost:8000/
```

Docker Compose starts:

- Redis
- FastAPI API
- Celery worker for the `reports` queue

Stop everything:

```bash
docker compose down
```

## Submit A Report

1. Open `http://localhost:8000/`.
2. Enter a topic, report type, and tone.
3. Submit the form.
4. The app redirects to `/reports/{run_id}`.
5. The status page polls `/reports/api/{run_id}` every 2 seconds.
6. The final report appears when the TaskFlow run reaches `SUCCESS`.

## Useful Endpoints

- `/`
- `/reports/{run_id}`
- `/reports/api/{run_id}`
- `/taskflow`
- `/taskflow/docs`
- `/taskflow/api/queues`
- `/taskflow/api/workers/commands`

## Expected Behavior

- `generate_report` routes to the `reports` queue.
- Lifecycle moves from `QUEUED` to `PROCESSING` to `SUCCESS`.
- Redis stores lifecycle state.
- The generated report appears on the status page.
- TaskFlow dashboard shows the recent run.
- TaskFlow docs show the registered task schema and queue.

## Worker Command

The worker command matches TaskFlow's generated command:

```bash
celery -A celery_app worker --loglevel=info -Q reports
```

Confirm through:

```bash
curl http://localhost:8000/taskflow/api/workers/commands
```

## Screenshot Checklist

- Submission page
- Status page
- TaskFlow dashboard
- TaskFlow docs
- Queue API
- Worker commands API

## Limitations

- No real LLM API calls.
- No database persistence.
- No PDF export.
- No email sending.
- No retries or SSE.
- No authentication.
