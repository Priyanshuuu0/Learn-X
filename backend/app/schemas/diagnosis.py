"""Diagnosis and recommendation schemas."""

from pydantic import BaseModel
from datetime import datetime


class WeaknessDetail(BaseModel):
    concept_name: str
    error_count: int
    error_rate: float
    severity: str  # high | medium | low


class PatternDetail(BaseModel):
    pattern_type: str
    description: str
    affected_concepts: list[str]
    evidence_score: float


class DiagnosisResponse(BaseModel):
    id: int
    assessment_id: int
    root_concept_name: str
    root_concept_id: int
    confidence: float
    confidence_label: str  # high | medium | low
    reason: str
    detected_weaknesses: list[WeaknessDetail]
    patterns: list[PatternDetail]
    prerequisite_chain: list[str]
    created_at: datetime | None = None


class LearningContent(BaseModel):
    title: str
    explanation: str
    examples: list[dict]
    key_points: list[str]


class PracticeQuestion(BaseModel):
    id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    difficulty: str


class RecommendationResponse(BaseModel):
    intervention_id: int
    concept_name: str
    concept_id: int
    recommendation: str
    learning_content: LearningContent
    practice_questions: list[PracticeQuestion]
    completed: bool


class RetestStartResponse(BaseModel):
    retest_id: int
    diagnosis_id: int
    concept_name: str
    questions: list[PracticeQuestion]
    total_questions: int


class RetestSubmitRequest(BaseModel):
    answers: list[dict]  # [{question_id: int, selected_answer: str}]


class ImprovementResponse(BaseModel):
    student_name: str
    root_concept: str
    before_score: float
    after_score: float
    improvement: float
    before_correct: int
    before_total: int
    after_correct: int
    after_total: int
    concept_mastery_before: float
    concept_mastery_after: float
    mastery_improvement: float
    status: str  # improved | declined | unchanged
    remaining_weaknesses: list[str]
    details: dict
