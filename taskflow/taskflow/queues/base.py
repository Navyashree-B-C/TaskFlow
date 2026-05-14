from __future__ import annotations

from typing import Protocol

from ..core.registry import TaskDefinition


class QueueAdapter(Protocol):
    def enqueue(self, definition: TaskDefinition, run_id: str, payload: dict) -> str: ...
