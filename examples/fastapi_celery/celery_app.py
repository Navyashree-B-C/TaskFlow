from __future__ import annotations

from celery import Celery

from taskflow.lifecycle.signals import configure_lifecycle_signals
from taskflow.storage.redis import RedisStorage

from .config import REDIS_URL

celery_app = Celery("taskflow_example", broker=REDIS_URL, backend=REDIS_URL)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

configure_lifecycle_signals(RedisStorage(REDIS_URL))

import examples.fastapi_celery.tasks  # noqa: E402,F401 - register Celery tasks
