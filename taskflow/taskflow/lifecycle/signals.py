from __future__ import annotations

import logging

from celery import signals

from ..storage.base import StorageBackend

logger = logging.getLogger(__name__)

_storage: StorageBackend | None = None


def configure_lifecycle_signals(storage: StorageBackend) -> None:
    global _storage
    _storage = storage


def _run_id(kwargs: dict | None) -> str | None:
    if not kwargs:
        return None
    value = kwargs.get("taskflow_run_id") or kwargs.get("taskflow_task_id")
    return str(value) if value is not None else None


@signals.task_prerun.connect
def _on_task_prerun(sender=None, task_id=None, task=None, kwargs=None, **extra: object) -> None:
    run_id = _run_id(kwargs)
    if run_id is None or _storage is None:
        return
    try:
        _storage.mark_processing(run_id)
    except Exception:
        logger.exception("TaskFlow mark_processing failed run_id=%s", run_id)


@signals.task_postrun.connect
def _on_task_postrun(
    sender=None,
    task_id=None,
    task=None,
    args=None,
    kwargs=None,
    retval=None,
    state=None,
    **extra: object,
) -> None:
    run_id = _run_id(kwargs)
    if run_id is None or _storage is None or state == "FAILURE":
        return
    try:
        _storage.mark_success(run_id, retval)
    except Exception:
        logger.exception("TaskFlow mark_success failed run_id=%s", run_id)


@signals.task_failure.connect
def _on_task_failure(
    sender=None,
    task_id=None,
    exception=None,
    args=None,
    kwargs=None,
    **extra: object,
) -> None:
    run_id = _run_id(kwargs)
    if run_id is None or _storage is None:
        return
    error = str(exception) if exception is not None else "unknown error"
    try:
        _storage.mark_failed(run_id, error)
    except Exception:
        logger.exception("TaskFlow mark_failed failed run_id=%s", run_id)
