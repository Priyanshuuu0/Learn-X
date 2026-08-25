"""Recommendations router: get and manage learning interventions."""

import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.user import User, Student
from app.models.diagnosis import Diagnosis, Intervention
from app.models.question import Question
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])


def _get_student(user: User, db: Session) -> Student:
    student = db.query(Student).filter(Student.user_id == user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return student


@router.get("/{student_id}")
def get_recommendations(
    student_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all recommendations/interventions for a student."""
    interventions = (
        db.query(Intervention)
        .options(joinedload(Intervention.concept))
        .filter(Intervention.student_id == student_id)
        .order_by(Intervention.created_at.desc())
        .all()
    )

    results = []
    for iv in interventions:
        practice_q_ids = json.loads(iv.practice_questions) if iv.practice_questions else []
        learning_content = json.loads(iv.learning_content) if iv.learning_content else {}

        # Fetch practice questions
        practice_qs = []
        if practice_q_ids:
            questions = db.query(Question).filter(Question.id.in_(practice_q_ids)).all()
            practice_qs = [
                {
                    "id": q.id,
                    "question_text": q.question_text,
                    "option_a": q.option_a,
                    "option_b": q.option_b,
                    "option_c": q.option_c,
                    "option_d": q.option_d,
                    "difficulty": q.difficulty,
                }
                for q in questions
            ]

        results.append({
            "intervention_id": iv.id,
            "concept_name": iv.concept.name,
            "concept_id": iv.concept_id,
            "recommendation": iv.recommendation,
            "learning_content": learning_content,
            "practice_questions": practice_qs,
            "completed": iv.completed,
            "diagnosis_id": iv.diagnosis_id,
        })

    return results


@router.get("/latest/me")
def get_my_latest_recommendation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the latest recommendation for the current student."""
    student = _get_student(current_user, db)

    intervention = (
        db.query(Intervention)
        .options(joinedload(Intervention.concept))
        .filter(Intervention.student_id == student.id)
        .order_by(Intervention.created_at.desc())
        .first()
    )

    if not intervention:
        raise HTTPException(status_code=404, detail="No recommendations found")

    practice_q_ids = json.loads(intervention.practice_questions) if intervention.practice_questions else []
    learning_content = json.loads(intervention.learning_content) if intervention.learning_content else {}

    practice_qs = []
    if practice_q_ids:
        questions = db.query(Question).filter(Question.id.in_(practice_q_ids)).all()
        practice_qs = [
            {
                "id": q.id,
                "question_text": q.question_text,
                "option_a": q.option_a,
                "option_b": q.option_b,
                "option_c": q.option_c,
                "option_d": q.option_d,
                "difficulty": q.difficulty,
            }
            for q in questions
        ]

    return {
        "intervention_id": intervention.id,
        "concept_name": intervention.concept.name,
        "concept_id": intervention.concept_id,
        "recommendation": intervention.recommendation,
        "learning_content": learning_content,
        "practice_questions": practice_qs,
        "completed": intervention.completed,
        "diagnosis_id": intervention.diagnosis_id,
    }


@router.post("/{intervention_id}/complete")
def complete_intervention(
    intervention_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark an intervention as completed."""
    student = _get_student(current_user, db)

    intervention = (
        db.query(Intervention)
        .filter(Intervention.id == intervention_id, Intervention.student_id == student.id)
        .first()
    )

    if not intervention:
        raise HTTPException(status_code=404, detail="Intervention not found")

    from datetime import datetime, timezone
    intervention.completed = True
    intervention.completed_at = datetime.now(timezone.utc)
    db.commit()

    return {"message": "Intervention marked as completed", "intervention_id": intervention_id}
