from __future__ import annotations

from .celery_app import celery_app


@celery_app.task(name="examples.sample_add")
def sample_add(taskflow_task_id: str, a: int, b: int) -> dict[str, int]:
    return {"result": a + b}


@celery_app.task(name="examples.generate_report")
def generate_report(taskflow_task_id: str, report_name: str, include_summary: bool = True) -> dict[str, str]:
    summary_suffix = "summary" if include_summary else "detail"
    return {
        "report_id": f"{report_name}-{summary_suffix}",
        "status": "generated",
    }
