from __future__ import annotations

from typing import Any

from celery import Celery
from fastapi import FastAPI
from pydantic import BaseModel

from ..api.router import create_api_router, create_dashboard_router
from ..core.registry import TaskDefinition, TaskRegistry
from ..core.registry import DEFAULT_QUEUE
from ..lifecycle.signals import configure_lifecycle_signals
from ..queues.base import QueueAdapter
from ..queues.celery import CeleryAdapter
from ..storage.base import StorageBackend
from ..storage.redis import RedisStorage


class TaskFlow:
    def __init__(
        self,
        app: FastAPI,
        celery_app: Celery,
        storage_url: str = "redis://localhost:6379/0",
        mount_path: str = "/taskflow",
        celery_app_path: str | None = None,
        storage: StorageBackend | None = None,
        queue: QueueAdapter | None = None,
    ) -> None:
        self.app = app
        self.celery_app = celery_app
        self.mount_path = mount_path.rstrip("/") or "/taskflow"
        self.celery_app_path = celery_app_path
        self.registry = TaskRegistry()
        self.storage = storage or RedisStorage(storage_url)
        self.queue = queue or CeleryAdapter(celery_app)
        configure_lifecycle_signals(self.storage)
        self._mounted = False

    def task(
        self,
        *,
        name: str,
        celery_task_name: str,
        input_model: type[BaseModel],
        output_model: type[BaseModel] | None = None,
        description: str | None = None,
        queue: str | None = None,
        tags: list[str] | None = None,
        examples: list[dict[str, Any]] | None = None,
    ) -> TaskDefinition:
        definition = TaskDefinition(
            name=name,
            celery_task_name=celery_task_name,
            description=description,
            queue=queue or DEFAULT_QUEUE,
            tags=tags or [],
            input_model=input_model,
            output_model=output_model,
            examples=examples or [],
        )
        self.registry.register(definition)
        return definition

    def mount(self) -> None:
        if self._mounted:
            return
        self.app.include_router(
            create_api_router(
                self.registry,
                self.storage,
                self.queue,
                celery_app_path=self.celery_app_path,
            ),
            prefix=self.mount_path,
        )
        self.app.include_router(
            create_dashboard_router(self.registry, mount_path=self.mount_path),
            prefix=self.mount_path,
        )
        self._mounted = True
