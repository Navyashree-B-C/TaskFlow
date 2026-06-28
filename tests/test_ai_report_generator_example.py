from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

EXAMPLE_DIR = Path(__file__).resolve().parents[1] / "examples" / "ai_report_generator"
sys.path.insert(0, str(EXAMPLE_DIR))


def _openapi_paths(app) -> set[str]:
    return set(app.openapi()["paths"].keys())


def test_ai_report_generator_app_imports_and_mounts_taskflow() -> None:
    module = importlib.import_module("app")
    paths = _openapi_paths(module.app)

    assert "/" in paths
    assert "/reports/{run_id}" in paths
    assert "/reports/api/{run_id}" in paths
    assert "/taskflow/api/tasks" in paths
    assert "/taskflow/api/workers/commands" in paths


def test_ai_report_generator_task_registration_exists() -> None:
    module = importlib.import_module("app")
    definition = module.taskflow.registry.get("generate_report")

    assert definition is not None
    assert definition.queue == "reports"
    assert definition.celery_task_name == "ai_report_generator.generate_report"


def test_generate_report_input_validation() -> None:
    schemas = importlib.import_module("schemas")

    payload = schemas.GenerateReportInput(topic="AI adoption")
    assert payload.report_type == "Executive Summary"
    assert payload.tone == "Formal"

    with pytest.raises(ValidationError):
        schemas.GenerateReportInput(topic="AI")


def test_generate_report_returns_expected_output_shape() -> None:
    tasks = importlib.import_module("tasks")

    result = tasks.generate_report(
        taskflow_task_id="run-1",
        topic="Impact of AI in Indian healthcare",
        report_type="Executive Summary",
        tone="Strategic",
    )

    assert result["title"] == "Executive Summary: Impact of AI in Indian healthcare"
    assert isinstance(result["key_points"], list)
    assert isinstance(result["risks"], list)
    assert isinstance(result["recommendations"], list)
    assert result["conclusion"]
