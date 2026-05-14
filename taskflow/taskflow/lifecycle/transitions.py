from __future__ import annotations

from .models import TaskRunStatus

TERMINAL_STATUSES = {TaskRunStatus.SUCCESS, TaskRunStatus.FAILED}


def is_terminal(status: TaskRunStatus) -> bool:
    return status in TERMINAL_STATUSES


def can_transition(current: TaskRunStatus, target: TaskRunStatus) -> bool:
    if current == target:
        return True
    if is_terminal(current):
        return False
    return True
