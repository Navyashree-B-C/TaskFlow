# FastAPI + Celery Example

This example shows how to mount TaskFlow into a FastAPI application and
connect it to Celery with Redis.

## Run With Docker Compose

Install Docker Desktop or Docker Engine first. The `docker` CLI must be available on your `PATH`.

From the repository root:

```bash
docker compose up --build
```

Open:

```text
http://localhost:8000/taskflow
http://localhost:8000/taskflow/docs
```

Docker Compose starts:

- Redis
- FastAPI API
- Celery worker for the `default` queue
- Celery worker for the `reports` queue

Stop everything with:

```bash
docker compose down
```

## Run Locally

### Run Redis

```bash
docker run -d --name taskflow-redis -p 6379:6379 redis:7-alpine
```

Optional environment file from the repository root:

```bash
cp .env.example .env
```

### Install

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Run API

```bash
uvicorn examples.fastapi_celery.main:app --reload --port 8000
```

Open:

```text
http://localhost:8000/taskflow
```

### Run Worker

```bash
celery -A examples.fastapi_celery.celery_app worker --loglevel=info -Q default
```

In another terminal, run the reports queue worker:

```bash
celery -A examples.fastapi_celery.celery_app worker --loglevel=info -Q reports
```

TaskFlow can show registered queues:

```bash
curl http://localhost:8000/taskflow/api/queues
```

TaskFlow can generate worker commands for registered queues:

```bash
curl http://localhost:8000/taskflow/api/workers/commands
```

## Enqueue A Task

Default queue task:

```bash
curl -X POST http://localhost:8000/taskflow/api/tasks/sample_add/enqueue \
  -H "Content-Type: application/json" \
  -d '{"payload":{"a":1,"b":2}}'
```

Custom `reports` queue task:

```bash
curl -X POST http://localhost:8000/taskflow/api/tasks/generate_report/enqueue \
  -H "Content-Type: application/json" \
  -d '{"payload":{"report_name":"weekly-usage","include_summary":true}}'
```

Use the returned `run_id`:

```bash
curl http://localhost:8000/taskflow/api/runs/{run_id}
```
