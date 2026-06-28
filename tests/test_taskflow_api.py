from fastapi import FastAPI
from pydantic import BaseModel
from starlette.testclient import TestClient

from taskflow import TaskFlow
from taskflow.core.registry import TaskDefinition
from taskflow.storage.memory import InMemoryStorage


class AddInput(BaseModel):
    a: int
    b: int


class FakeQueue:
    def __init__(self) -> None:
        self.enqueued: list[tuple[TaskDefinition, str, dict]] = []

    def enqueue(self, definition: TaskDefinition, run_id: str, payload: dict) -> str:
        self.enqueued.append((definition, run_id, payload))
        return "celery-123"


def create_client(
    *,
    queue_name: str | None = None,
    celery_app_path: str | None = "examples.fastapi_celery.celery_app",
) -> tuple[TestClient, FakeQueue, InMemoryStorage]:
    app = FastAPI()
    storage = InMemoryStorage()
    queue = FakeQueue()
    taskflow = TaskFlow(
        app=app,
        celery_app=None,  # type: ignore[arg-type]
        storage=storage,
        queue=queue,
        mount_path="/taskflow",
        celery_app_path=celery_app_path,
    )
    taskflow.task(
        name="add",
        celery_task_name="tasks.add",
        input_model=AddInput,
        description="Add numbers",
        queue=queue_name,
    )
    taskflow.mount()
    return TestClient(app), queue, storage


def test_lists_registered_tasks() -> None:
    client, _, _ = create_client()

    response = client.get("/taskflow/api/tasks")

    assert response.status_code == 200
    body = response.json()
    assert body[0]["name"] == "add"
    assert body[0]["input_schema"]["properties"]["a"]["type"] == "integer"


def test_enqueues_registered_task() -> None:
    client, queue, storage = create_client()

    response = client.post("/taskflow/api/tasks/add/enqueue", json={"payload": {"a": 1, "b": 2}})

    assert response.status_code == 202
    body = response.json()
    assert body["task_name"] == "add"
    assert body["status"] == "QUEUED"
    assert len(queue.enqueued) == 1
    assert queue.enqueued[0][2] == {"a": 1, "b": 2}
    assert queue.enqueued[0][0].queue == "default"
    assert storage.get_run(body["run_id"]) is not None


def test_enqueues_task_to_custom_registered_queue() -> None:
    client, queue, _ = create_client(queue_name="math")

    response = client.post("/taskflow/api/tasks/add/enqueue", json={"payload": {"a": 1, "b": 2}})

    assert response.status_code == 202
    assert queue.enqueued[0][0].queue == "math"


def test_lists_registered_queues() -> None:
    client, _, _ = create_client(queue_name="math")

    response = client.get("/taskflow/api/queues")

    assert response.status_code == 200
    assert response.json() == [{"name": "math", "tasks": ["add"]}]


def test_generates_worker_commands_for_registered_queues() -> None:
    client, _, _ = create_client(queue_name="math")

    response = client.get("/taskflow/api/workers/commands")

    assert response.status_code == 200
    assert response.json() == [
        {
            "queue": "math",
            "command": "celery -A examples.fastapi_celery.celery_app worker --loglevel=info -Q math",
        }
    ]


def test_worker_commands_are_empty_without_celery_app_path() -> None:
    client, _, _ = create_client(celery_app_path=None)

    response = client.get("/taskflow/api/workers/commands")

    assert response.status_code == 200
    assert response.json() == []


def test_rejects_invalid_payload() -> None:
    client, _, _ = create_client()

    response = client.post("/taskflow/api/tasks/add/enqueue", json={"payload": {"a": 1}})

    assert response.status_code == 422


def test_reads_run_detail() -> None:
    client, _, _ = create_client()
    enqueue_response = client.post("/taskflow/api/tasks/add/enqueue", json={"payload": {"a": 1, "b": 2}})
    run_id = enqueue_response.json()["run_id"]

    response = client.get(f"/taskflow/api/runs/{run_id}")

    assert response.status_code == 200
    assert response.json()["run_id"] == run_id


def test_unknown_task_returns_404() -> None:
    client, _, _ = create_client()

    response = client.get("/taskflow/api/tasks/missing")

    assert response.status_code == 404


def test_dashboard_route_renders() -> None:
    client, _, _ = create_client()

    response = client.get("/taskflow")

    assert response.status_code == 200
    assert "TaskFlow" in response.text
    assert "add" in response.text
    assert "/taskflow/api/runs?limit=25" in response.text


def test_task_docs_route_renders_registered_schema() -> None:
    client, _, _ = create_client()

    response = client.get("/taskflow/docs")

    assert response.status_code == 200
    assert "TaskFlow Docs" in response.text
    assert "Input Schema" in response.text
