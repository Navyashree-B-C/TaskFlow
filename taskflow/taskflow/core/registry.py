from __future__ import annotations

from typing import Any

from pydantic import BaseModel

DEFAULT_QUEUE = "default"


class TaskDefinition(BaseModel):
    name: str
    celery_task_name: str
    description: str | None = None
    queue: str = DEFAULT_QUEUE
    tags: list[str] = []
    input_model: type[BaseModel]
    output_model: type[BaseModel] | None = None
    examples: list[dict[str, Any]] = []

    model_config = {"arbitrary_types_allowed": True}

    def input_schema(self) -> dict[str, Any]:
        return self.input_model.model_json_schema()

    def output_schema(self) -> dict[str, Any] | None:
        if self.output_model is None:
            return None
        return self.output_model.model_json_schema()


class TaskDefinitionPublic(BaseModel):
    name: str
    description: str | None = None
    queue: str = DEFAULT_QUEUE
    tags: list[str] = []
    input_schema: dict[str, Any]
    output_schema: dict[str, Any] | None = None
    examples: list[dict[str, Any]] = []


class TaskRegistry:
    def __init__(self) -> None:
        self._tasks: dict[str, TaskDefinition] = {}

    def register(self, definition: TaskDefinition) -> None:
        if definition.name in self._tasks:
            msg = f"Task already registered: {definition.name}"
            raise ValueError(msg)
        self._tasks[definition.name] = definition

    def get(self, name: str) -> TaskDefinition | None:
        return self._tasks.get(name)

    def list(self) -> list[TaskDefinition]:
        return sorted(self._tasks.values(), key=lambda task: task.name)

    def queues(self) -> list[str]:
        return sorted({task.queue for task in self._tasks.values()})

    def tasks_by_queue(self) -> dict[str, list[str]]:
        grouped: dict[str, list[str]] = {}
        for task in self.list():
            grouped.setdefault(task.queue, []).append(task.name)
        return dict(sorted(grouped.items()))


def to_public_definition(definition: TaskDefinition) -> TaskDefinitionPublic:
    return TaskDefinitionPublic(
        name=definition.name,
        description=definition.description,
        queue=definition.queue,
        tags=definition.tags,
        input_schema=definition.input_schema(),
        output_schema=definition.output_schema(),
        examples=definition.examples,
    )
