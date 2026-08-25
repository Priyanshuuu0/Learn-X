"""Assessment router: start, get, submit assessments."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Student
from app.services.auth_service import get_current_user
from app.services.assessment_service import start_assessment, submit_assessment, get_assessment_results
from app.schemas.assessment import AssessmentSubmit

router = APIRouter(prefix="/api/assessment", tags=["Assessment"])


def _get_student(user: User, db: Session) -> Student:
    student = db.query(Student).filter(Student.user_id == user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return student


@router.post("/start")
def start(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start a new mathematics assessment."""
    student = _get_student(current_user, db)
    result = start_assessment(db, student.id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/{assessment_id}")
def get_assessment(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get assessment details and questions."""
    student = _get_student(current_user, db)
    result = get_assessment_results(db, assessment_id, student.id)
    if not result:
        # It might be in-progress; return questions
        from app.models.assessment import Assessment
        assessment = db.query(Assessment).filter(
            Assessment.id == assessment_id,
            Assessment.student_id == student.id,
        ).first()
        if not assessment:
            raise HTTPException(status_code=404, detail="Assessment not found")
        if assessment.status == "in_progress":
            return start_assessment(db, student.id)
        raise HTTPException(status_code=404, detail="Assessment not found")
    return result


@router.post("/{assessment_id}/submit")
def submit(
    assessment_id: int,
    data: AssessmentSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit assessment answers."""
    student = _get_student(current_user, db)
    answers = [{"question_id": a.question_id, "selected_answer": a.selected_answer} for a in data.answers]
    result = submit_assessment(db, assessment_id, student.id, answers)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/{assessment_id}/results")
def results(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get assessment results."""
    student = _get_student(current_user, db)
    result = get_assessment_results(db, assessment_id, student.id)
    if not result:
        raise HTTPException(status_code=404, detail="Assessment results not found")
    return result
