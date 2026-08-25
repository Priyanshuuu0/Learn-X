"""Re-test router: start, submit, and view improvement."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Student
from app.services.auth_service import get_current_user
from app.services.retest_service import start_retest, submit_retest, get_improvement

router = APIRouter(prefix="/api/retest", tags=["Re-test"])


def _get_student(user: User, db: Session) -> Student:
    student = db.query(Student).filter(Student.user_id == user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return student


@router.post("/start")
def start(
    diagnosis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start a re-test based on a diagnosis."""
    student = _get_student(current_user, db)
    result = start_retest(db, student.id, diagnosis_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.post("/{retest_id}/submit")
def submit(
    retest_id: int,
    data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit re-test answers."""
    student = _get_student(current_user, db)
    answers = data.get("answers", [])
    result = submit_retest(db, retest_id, student.id, answers)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/{retest_id}/results")
def results(
    retest_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get re-test improvement results."""
    student = _get_student(current_user, db)
    result = get_improvement(db, retest_id, student.id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result
