"""Assessment and answer schemas."""

from pydantic import BaseModel
from datetime import datetime


class QuestionOut(BaseModel):
    id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    concept_name: str | None = None
    difficulty: str

    model_config = {"from_attributes": True}


class AnswerSubmit(BaseModel):
    question_id: int
    selected_answer: str  # a, b, c, or d


class AssessmentSubmit(BaseModel):
    answers: list[AnswerSubmit]


class AnswerResult(BaseModel):
    question_id: int
    question_text: str
    selected_answer: str | None
    correct_answer: str
    is_correct: bool
    concept_name: str
    explanation: str | None
    mistake_type: str | None


class ConceptScore(BaseModel):
    concept_name: str
    correct: int
    total: int
    score: float


class AssessmentStartResponse(BaseModel):
    assessment_id: int
    title: str
    questions: list[QuestionOut]
    total_questions: int


class AssessmentResultResponse(BaseModel):
    assessment_id: int
    title: str
    score: float
    total_questions: int
    correct_count: int
    answers: list[AnswerResult]
    concept_scores: list[ConceptScore]
    status: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
