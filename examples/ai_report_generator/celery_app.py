from __future__ import annotations

import os

from celery import Celery

from taskflow.lifecycle.signals import configure_lifecycle_signals
from taskflow.storage.redis import RedisStorage

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery("ai_report_generator", broker=REDIS_URL, backend=REDIS_URL)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

configure_lifecycle_signals(RedisStorage(REDIS_URL))

import tasks  # noqa: E402,F401 - register Celery tasks
