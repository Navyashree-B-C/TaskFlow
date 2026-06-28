from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from celery_app import celery_app
from schemas import GenerateReportInput, GenerateReportOutput
from taskflow import TaskFlow
from taskflow.lifecycle.models import TaskRun, TaskRunStatus, to_public_run

BASE_DIR = Path(__file__).resolve().parent
REDIS_URL = "redis://redis:6379/0"

app = FastAPI(title="AI Report Generator")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

taskflow = TaskFlow(
    app=app,
    celery_app=celery_app,
    storage_url="redis://redis:6379/0",
    mount_path="/taskflow",
    celery_app_path="celery_app",
)

taskflow.task(
    name="generate_report",
    celery_task_name="ai_report_generator.generate_report",
    input_model=GenerateReportInput,
    output_model=GenerateReportOutput,
    queue="reports",
    description="Generates a structured AI-style report from a topic.",
    tags=["reports", "demo"],
    examples=[
        {
            "payload": {
                "topic": "Impact of AI in Indian healthcare",
                "report_type": "Executive Summary",
                "tone": "Strategic",
            }
        }
    ],
)

taskflow.mount()


def enqueue_report(payload: GenerateReportInput) -> str:
    definition = taskflow.registry.get("generate_report")
    if definition is None:
        raise RuntimeError("generate_report task is not registered")

    run = TaskRun(
        run_id=str(uuid.uuid4()),
        task_name=definition.name,
        status=TaskRunStatus.QUEUED,
    )
    taskflow.storage.create_run(run)

    try:
        celery_task_id = taskflow.queue.enqueue(definition, run.run_id, payload.model_dump())
    except Exception as exc:
        taskflow.storage.mark_failed(run.run_id, f"enqueue failed: {exc!s}")
        raise

    taskflow.storage.set_celery_task_id(run.run_id, celery_task_id)
    return run.run_id


@app.get("/")
def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "defaults": GenerateReportInput(
                topic="Impact of AI in Indian healthcare",
                report_type="Executive Summary",
                tone="Strategic",
            ),
            "errors": [],
        },
    )


@app.post("/reports")
def create_report(
    request: Request,
    topic: str = Form(...),
    report_type: str = Form("Executive Summary"),
    tone: str = Form("Formal"),
):
    try:
        payload = GenerateReportInput(
            topic=topic,
            report_type=report_type,
            tone=tone,
        )
    except ValidationError as exc:
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "defaults": {
                    "topic": topic,
                    "report_type": report_type,
                    "tone": tone,
                },
                "errors": [error["msg"] for error in exc.errors()],
            },
            status_code=422,
        )

    run_id = enqueue_report(payload)
    return RedirectResponse(url=f"/reports/{run_id}", status_code=303)


@app.get("/reports/{run_id}")
def report_status(request: Request, run_id: str):
    run = taskflow.storage.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Unknown run_id")

    return templates.TemplateResponse(
        request,
        "report_status.html",
        {
            "run": to_public_run(run),
        },
    )


@app.get("/reports/api/{run_id}")
def report_status_api(run_id: str):
    run = taskflow.storage.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Unknown run_id")
    return to_public_run(run)
