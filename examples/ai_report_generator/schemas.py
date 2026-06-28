from __future__ import annotations

from pydantic import BaseModel, Field


class GenerateReportInput(BaseModel):
    topic: str = Field(..., min_length=5)
    report_type: str = "Executive Summary"
    tone: str = "Formal"


class GenerateReportOutput(BaseModel):
    title: str
    overview: str
    key_points: list[str]
    risks: list[str]
    recommendations: list[str]
    conclusion: str
