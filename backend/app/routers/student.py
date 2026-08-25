"""Student router: dashboard, progress, assessments list."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.user import User, Student
from app.models.assessment import Assessment
from app.models.diagnosis import Diagnosis, Intervention
from app.models.concept import Concept
from app.services.auth_service import get_current_user
from app.knowledge_graph.graph import KnowledgeGraph

router = APIRouter(prefix="/api/student", tags=["Student"])


def _get_student(user: User, db: Session) -> Student:
    student = db.query(Student).filter(Student.user_id == user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return student


@router.get("/dashboard")
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get student dashboard data."""
    student = _get_student(current_user, db)
    kg = KnowledgeGraph(db)
    mastery_map = kg._calculate_student_mastery(student.id)

    # Overall mastery
    if mastery_map:
        overall_mastery = round(sum(mastery_map.values()) / len(mastery_map), 1)
    else:
        overall_mastery = 0

    # Concept mastery breakdown
    concepts = db.query(Concept).all()
    weak = []
    strong = []
    for c in concepts:
        m = mastery_map.get(c.id)
        if m is None:
            continue
        entry = {
            "concept_id": c.id,
            "concept_name": c.name,
            "mastery_level": m,
            "status": "strong" if m >= 75 else "moderate" if m >= 50 else "weak",
        }
        if m < 60:
            weak.append(entry)
        else:
            strong.append(entry)

    # Recent assessments
    assessments = (
        db.query(Assessment)
        .filter(Assessment.student_id == student.id)
        .order_by(Assessment.created_at.desc())
        .limit(5)
        .all()
    )

    recent_assessments = [
        {
            "id": a.id,
            "title": a.title,
            "score": a.score,
            "total_questions": a.total_questions,
            "correct_count": a.correct_count,
            "status": a.status,
            "created_at": a.created_at.isoformat() if a.created_at else None,
            "has_diagnosis": db.query(Diagnosis).filter(Diagnosis.assessment_id == a.id).first() is not None,
        }
        for a in assessments
    ]

    recent_score = assessments[0].score if assessments and assessments[0].score is not None else None

    # Recommended action
    recommended_action = None
    if not assessments:
        recommended_action = "Take your first Mathematics assessment to begin!"
    elif weak:
        latest_diagnosis = (
            db.query(Diagnosis)
            .filter(Diagnosis.student_id == student.id)
            .order_by(Diagnosis.created_at.desc())
            .first()
        )
        if latest_diagnosis:
            intervention = (
                db.query(Intervention)
                .filter(Intervention.diagnosis_id == latest_diagnosis.id)
                .first()
            )
            if intervention and not intervention.completed:
                recommended_action = f"Complete your personalized practice on '{latest_diagnosis.root_concept.name}'"
            else:
                recommended_action = "Take a re-test to verify your improvement!"
        else:
            recommended_action = "Run AI diagnosis on your latest assessment"
    else:
        recommended_action = "Great progress! Take another assessment to continue improving."

    return {
        "student_id": student.id,
        "student_name": current_user.name,
        "overall_mastery": overall_mastery,
        "recent_score": recent_score,
        "total_assessments": len(assessments),
        "weak_concepts": weak,
        "strong_concepts": strong,
        "recent_assessments": recent_assessments,
        "recommended_action": recommended_action,
    }


@router.get("/progress")
def get_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get student learning progress over time."""
    student = _get_student(current_user, db)
    kg = KnowledgeGraph(db)

    assessments = (
        db.query(Assessment)
        .filter(Assessment.student_id == student.id, Assessment.status == "completed")
        .order_by(Assessment.created_at)
        .all()
    )

    progress = []
    cumulative_correct = 0
    cumulative_total = 0

    for a in assessments:
        cumulative_correct += (a.correct_count or 0)
        cumulative_total += (a.total_questions or 0)
        cumulative_mastery = round((cumulative_correct / cumulative_total) * 100, 1) if cumulative_total > 0 else 0

        progress.append({
            "date": a.created_at.isoformat() if a.created_at else None,
            "assessment_id": a.id,
            "score": a.score or 0,
            "mastery": cumulative_mastery,
        })

    # Determine trend
    if len(progress) >= 2:
        recent = progress[-1]["score"]
        earlier = progress[0]["score"]
        if recent > earlier + 5:
            trend = "improving"
        elif recent < earlier - 5:
            trend = "declining"
        else:
            trend = "stable"
    else:
        trend = "stable"

    return {
        "student_id": student.id,
        "progress": progress,
        "overall_trend": trend,
    }


@router.get("/assessments")
def list_assessments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all assessments for the current student."""
    student = _get_student(current_user, db)

    assessments = (
        db.query(Assessment)
        .filter(Assessment.student_id == student.id)
        .order_by(Assessment.created_at.desc())
        .all()
    )

    return [
        {
            "id": a.id,
            "title": a.title,
            "score": a.score,
            "total_questions": a.total_questions,
            "correct_count": a.correct_count,
            "status": a.status,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in assessments
    ]
