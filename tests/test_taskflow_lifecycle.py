from taskflow.lifecycle.models import TaskRun, TaskRunStatus
from taskflow.lifecycle.transitions import can_transition, is_terminal
from taskflow.storage.memory import InMemoryStorage


def test_success_and_failed_are_terminal_statuses() -> None:
    assert is_terminal(TaskRunStatus.SUCCESS)
    assert is_terminal(TaskRunStatus.FAILED)
    assert not is_terminal(TaskRunStatus.QUEUED)


def test_terminal_statuses_do_not_transition_to_late_states() -> None:
    assert not can_transition(TaskRunStatus.SUCCESS, TaskRunStatus.FAILED)
    assert not can_transition(TaskRunStatus.FAILED, TaskRunStatus.SUCCESS)
    assert not can_transition(TaskRunStatus.SUCCESS, TaskRunStatus.PROCESSING)


def test_memory_storage_preserves_success_after_late_failure_signal() -> None:
    storage = InMemoryStorage()
    storage.create_run(TaskRun(run_id="run-1", task_name="add", status=TaskRunStatus.QUEUED))

    storage.mark_processing("run-1")
    storage.mark_success("run-1", {"result": 3})
    storage.mark_failed("run-1", "late failure")

    run = storage.get_run("run-1")
    assert run is not None
    assert run.status == TaskRunStatus.SUCCESS
    assert run.result == {"result": 3}
    assert run.error is None


def test_memory_storage_preserves_failure_after_late_success_signal() -> None:
    storage = InMemoryStorage()
    storage.create_run(TaskRun(run_id="run-1", task_name="add", status=TaskRunStatus.QUEUED))

    storage.mark_processing("run-1")
    storage.mark_failed("run-1", "boom")
    storage.mark_success("run-1", {"result": 3})

    run = storage.get_run("run-1")
    assert run is not None
    assert run.status == TaskRunStatus.FAILED
    assert run.error == "boom"
    assert run.result is None
