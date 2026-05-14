# Contributing To TaskFlow

TaskFlow v0.1 is in alpha. Contributions should keep the package small, installable, and easy to understand.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Test

```bash
make test
```

## Run Example

```bash
docker compose up --build
```

Open:

```text
http://localhost:8000/taskflow
http://localhost:8000/taskflow/docs
```

## Scope Rules

For v0.1, do not add:

- retries;
- Server-Sent Events;
- worker inspect APIs;
- analytics;
- RBAC;
- Postgres;
- metrics;
- tracing;
- advanced dashboards.

Keep changes focused on installability, documentation, tests, package stability, and the v0.1 API contract.

## Pull Request Checklist

- Tests pass with `make test`.
- README or docs are updated when behavior changes.
- Public response shapes remain stable unless the change is explicitly approved.
- New package files are included in packaging metadata when needed.
- Examples remain copyable and runnable.
