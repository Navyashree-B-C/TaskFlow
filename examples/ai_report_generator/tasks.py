from __future__ import annotations

import time

from celery_app import celery_app
from schemas import GenerateReportOutput


def build_report(topic: str, report_type: str, tone: str) -> dict:
    report = GenerateReportOutput(
        title=f"{report_type}: {topic}",
        overview=(
            f"This {tone.lower()} report summarizes the topic '{topic}' "
            "using a deterministic AI-style structure for local testing."
        ),
        key_points=[
            f"{topic} is creating new operational opportunities.",
            "Adoption depends on clear governance and measurable outcomes.",
            "Teams should connect experimentation with business workflows.",
        ],
        risks=[
            "Poor data quality can weaken report accuracy.",
            "Unclear ownership can slow implementation.",
            "Overreliance on automation can hide review gaps.",
        ],
        recommendations=[
            "Start with a narrow, high-value use case.",
            "Define success metrics before scaling the workflow.",
            "Keep human review in the loop for important decisions.",
        ],
        conclusion=(
            f"{topic} can be valuable when paired with focused execution, "
            "clear accountability, and practical risk controls."
        ),
    )
    return report.model_dump()


@celery_app.task(name="ai_report_generator.generate_report")
def generate_report(
    taskflow_task_id: str,
    topic: str,
    report_type: str = "Executive Summary",
    tone: str = "Formal",
) -> dict:
    for _ in range(3):
        time.sleep(0.1)
    return build_report(topic=topic, report_type=report_type, tone=tone)
