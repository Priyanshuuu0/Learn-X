"""Student-facing schemas."""

from pydantic import BaseModel
from datetime import datetime


class ConceptMastery(BaseModel):
    concept_id: int
    concept_name: str
    mastery_level: float  # 0-100
    status: str  # strong | moderate | weak


class DashboardResponse(BaseModel):
    student_id: int
    student_name: str
    overall_mastery: float
    recent_score: float | None
    total_assessments: int
    weak_concepts: list[ConceptMastery]
    strong_concepts: list[ConceptMastery]
    recent_assessments: list[dict]
    recommended_action: str | None


class ProgressEntry(BaseModel):
    date: str
    assessment_id: int
    score: float
    mastery: float


class ProgressResponse(BaseModel):
    student_id: int
    progress: list[ProgressEntry]
    overall_trend: str  # improving | declining | stable
