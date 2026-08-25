"""Diagnosis service: orchestrates AI engine calls and retrieves stored diagnoses."""

import json
from sqlalchemy.orm import Session, joinedload
from app.models.assessment import Assessment, Answer
from app.models.question import Question
from app.models.diagnosis import Diagnosis
from app.ai.engine import diagnosis_engine


def run_diagnosis(db: Session, assessment_id: int, student_id: int) -> dict:
    """Run AI diagnosis on a completed assessment."""
    assessment = (
        db.query(Assessment)
        .options(
            joinedload(Assessment.answers)
            .joinedload(Answer.question)
            .joinedload(Question.concept)
        )
        .filter(
            Assessment.id == assessment_id,
            Assessment.student_id == student_id,
            Assessment.status == "completed",
        )
        .first()
    )

    if not assessment:
        return {"error": "Completed assessment not found"}

    # Check if diagnosis already exists
    existing = (
        db.query(Diagnosis)
        .filter(Diagnosis.assessment_id == assessment_id)
        .first()
    )
    if existing:
        return get_diagnosis(db, assessment_id, student_id)

    # Run the AI engine
    result = diagnosis_engine.run_diagnosis(db, assessment)
    return result


def get_diagnosis(db: Session, assessment_id: int, student_id: int) -> dict:
    """Get existing diagnosis for an assessment."""
    diagnosis = (
        db.query(Diagnosis)
        .options(joinedload(Diagnosis.root_concept))
        .filter(
            Diagnosis.assessment_id == assessment_id,
            Diagnosis.student_id == student_id,
        )
        .first()
    )

    if not diagnosis:
        return {"error": "No diagnosis found for this assessment"}

    from app.knowledge_graph.graph import KnowledgeGraph
    kg = KnowledgeGraph(db)
    prereq_chain = kg.get_prerequisite_chain(diagnosis.root_concept_id)

    weaknesses = json.loads(diagnosis.detected_weaknesses) if diagnosis.detected_weaknesses else []
    patterns = json.loads(diagnosis.pattern_details) if diagnosis.pattern_details else []

    return {
        "diagnosis": {
            "id": diagnosis.id,
            "assessment_id": diagnosis.assessment_id,
            "root_concept_name": diagnosis.root_concept.name,
            "root_concept_id": diagnosis.root_concept_id,
            "confidence": diagnosis.confidence,
            "confidence_label": (
                "high" if diagnosis.confidence >= 75
                else "medium" if diagnosis.confidence >= 50
                else "low"
            ),
            "reason": diagnosis.reason,
            "detected_weaknesses": weaknesses,
            "patterns": patterns,
            "prerequisite_chain": prereq_chain,
            "created_at": diagnosis.created_at.isoformat() if diagnosis.created_at else None,
        }
    }
