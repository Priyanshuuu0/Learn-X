"""Teacher dashboard schemas."""

from pydantic import BaseModel


class ClassOverview(BaseModel):
    total_students: int
    average_score: float
    average_mastery: float
    students_needing_attention: int
    total_assessments: int


class ConceptHeatmapEntry(BaseModel):
    concept_name: str
    concept_id: int
    struggling_count: int
    total_students: int
    average_mastery: float
    severity: str  # critical | warning | good


class StudentListEntry(BaseModel):
    student_id: int
    student_name: str
    email: str
    class_name: str
    latest_score: float | None
    overall_mastery: float
    weakest_concept: str | None
    root_cause: str | None
    status: str  # needs_attention | improving | on_track


class StudentDetailResponse(BaseModel):
    student_id: int
    student_name: str
    email: str
    class_name: str
    overall_mastery: float
    assessments: list[dict]
    diagnoses: list[dict]
    interventions: list[dict]
    retests: list[dict]
    concept_mastery: list[dict]
    learning_progress: list[dict]


class TeacherDashboardResponse(BaseModel):
    overview: ClassOverview
    concept_heatmap: list[ConceptHeatmapEntry]
    attention_students: list[StudentListEntry]
    recent_activity: list[dict]
