from starlette.testclient import TestClient

from examples.fastapi_celery.celery_app import celery_app
from examples.fastapi_celery.main import app


def test_example_registers_expected_celery_tasks() -> None:
    assert "examples.sample_add" in celery_app.tasks
    assert "examples.generate_report" in celery_app.tasks


def test_example_exposes_registered_queues_and_worker_commands() -> None:
    client = TestClient(app)

    queues_response = client.get("/taskflow/api/queues")
    commands_response = client.get("/taskflow/api/workers/commands")

    assert queues_response.status_code == 200
    assert queues_response.json() == [
        {"name": "default", "tasks": ["sample_add"]},
        {"name": "reports", "tasks": ["generate_report"]},
    ]
    assert commands_response.status_code == 200
    assert commands_response.json() == [
        {
            "queue": "default",
            "command": "celery -A examples.fastapi_celery.celery_app worker --loglevel=info -Q default",
        },
        {
            "queue": "reports",
            "command": "celery -A examples.fastapi_celery.celery_app worker --loglevel=info -Q reports",
        },
    ]
