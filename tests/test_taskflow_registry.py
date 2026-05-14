from pydantic import BaseModel
import pytest

from taskflow.core.registry import DEFAULT_QUEUE, TaskDefinition, TaskRegistry, to_public_definition


class ExampleInput(BaseModel):
    value: int


def test_registry_registers_and_lists_tasks() -> None:
    registry = TaskRegistry()
    definition = TaskDefinition(
        name="example",
        celery_task_name="tasks.example",
        input_model=ExampleInput,
        description="Example task",
    )

    registry.register(definition)

    assert registry.get("example") == definition
    assert registry.list() == [definition]
    assert definition.queue == DEFAULT_QUEUE


def test_registry_rejects_duplicate_task_names() -> None:
    registry = TaskRegistry()
    definition = TaskDefinition(
        name="example",
        celery_task_name="tasks.example",
        input_model=ExampleInput,
    )
    registry.register(definition)

    with pytest.raises(ValueError, match="Task already registered"):
        registry.register(definition)


def test_public_definition_includes_input_schema() -> None:
    definition = TaskDefinition(
        name="example",
        celery_task_name="tasks.example",
        input_model=ExampleInput,
    )

    public = to_public_definition(definition)

    assert public.name == "example"
    assert public.queue == DEFAULT_QUEUE
    assert public.input_schema["properties"]["value"]["type"] == "integer"


def test_registry_discovers_unique_queues_and_tasks_by_queue() -> None:
    registry = TaskRegistry()
    registry.register(TaskDefinition(name="a", celery_task_name="tasks.a", input_model=ExampleInput))
    registry.register(TaskDefinition(name="b", celery_task_name="tasks.b", input_model=ExampleInput, queue="emails"))
    registry.register(TaskDefinition(name="c", celery_task_name="tasks.c", input_model=ExampleInput, queue="emails"))

    assert registry.queues() == ["default", "emails"]
    assert registry.tasks_by_queue() == {
        "default": ["a"],
        "emails": ["b", "c"],
    }
