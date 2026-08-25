"""Diagnosis router: run and retrieve AI diagnoses."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Student
from app.services.auth_service import get_current_user
from app.services.diagnosis_service import run_diagnosis, get_diagnosis

router = APIRouter(prefix="/api/diagnosis", tags=["Diagnosis"])


def _get_student(user: User, db: Session) -> Student:
    student = db.query(Student).filter(Student.user_id == user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return student


@router.post("/{assessment_id}/run")
def run(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Run AI diagnosis on a completed assessment."""
    student = _get_student(current_user, db)
    result = run_diagnosis(db, assessment_id, student.id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/{assessment_id}")
def get(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get existing diagnosis for an assessment."""
    student = _get_student(current_user, db)
    result = get_diagnosis(db, assessment_id, student.id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result
