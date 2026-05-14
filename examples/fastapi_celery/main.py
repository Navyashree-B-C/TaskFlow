from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from taskflow import TaskFlow

from .celery_app import celery_app
from .config import REDIS_URL


class AddInput(BaseModel):
    a: int
    b: int


class AddOutput(BaseModel):
    result: int


class ReportInput(BaseModel):
    report_name: str
    include_summary: bool = True


class ReportOutput(BaseModel):
    report_id: str
    status: str


app = FastAPI(title="TaskFlow Example")

taskflow = TaskFlow(
    app=app,
    celery_app=celery_app,
    storage_url=REDIS_URL,
    mount_path="/taskflow",
    celery_app_path="examples.fastapi_celery.celery_app",
)
taskflow.task(
    name="sample_add",
    celery_task_name="examples.sample_add",
    input_model=AddInput,
    output_model=AddOutput,
    description="Adds two integers.",
    tags=["example", "math"],
    examples=[{"payload": {"a": 1, "b": 2}}],
)
taskflow.task(
    name="generate_report",
    celery_task_name="examples.generate_report",
    input_model=ReportInput,
    output_model=ReportOutput,
    description="Generates a lightweight report record.",
    queue="reports",
    tags=["example", "reports"],
    examples=[{"payload": {"report_name": "weekly-usage", "include_summary": True}}],
)
taskflow.mount()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
