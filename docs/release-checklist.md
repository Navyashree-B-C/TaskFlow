# Release Checklist

Target: `0.1.0-alpha`

Distribution name: `taskflow-observer`

Import package:

```python
from taskflow import TaskFlow
```

## Checks

- Confirm `pyproject.toml` version.
- Run `make test`.
- Verify editable install:

```bash
python -m pip install -e ".[dev]"
python -c "from taskflow import TaskFlow; print(TaskFlow.__name__)"
```

- Verify normal install:

```bash
python -m pip install .
python -c "from taskflow import TaskFlow; print(TaskFlow.__name__)"
```

- Run Docker example:

```bash
docker compose up --build
```

- Enqueue both example tasks.
- Confirm:
  - `/taskflow`
  - `/taskflow/docs`
  - `/taskflow/api/tasks`
  - `/taskflow/api/queues`
  - `/taskflow/api/workers/commands`

## Alpha Disclaimer

TaskFlow v0.1 is suitable for evaluation, local development, and alpha users. Public APIs may change before v1.0.
