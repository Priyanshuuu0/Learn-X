"""Teacher dashboard router: class overview, student list, concept heatmap."""

import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.user import User, Student, Teacher
from app.models.assessment import Assessment
from app.models.diagnosis import Diagnosis, Intervention, Retest
from app.models.concept import Concept
from app.services.auth_service import get_current_user, require_role
from app.knowledge_graph.graph import KnowledgeGraph

router = APIRouter(prefix="/api/teacher", tags=["Teacher"])


@router.get("/dashboard")
def get_dashboard(
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    """Get teacher dashboard with class overview and analytics."""
    students = db.query(Student).options(joinedload(Student.user)).all()
    kg = KnowledgeGraph(db)
    concepts = db.query(Concept).all()

    total_students = len(students)
    all_scores = []
    all_mastery = []
    attention_count = 0
    attention_students = []

    student_data = []
    for s in students:
        mastery_map = kg._calculate_student_mastery(s.id)
        overall_mastery = round(sum(mastery_map.values()) / len(mastery_map), 1) if mastery_map else 0

        latest_assessment = (
            db.query(Assessment)
            .filter(Assessment.student_id == s.id, Assessment.status == "completed")
            .order_by(Assessment.created_at.desc())
            .first()
        )

        latest_score = latest_assessment.score if latest_assessment else None
        if latest_score is not None:
            all_scores.append(latest_score)
        all_mastery.append(overall_mastery)

        # Determine weakest concept
        weakest = None
        weakest_val = 101
        for cid, m in mastery_map.items():
            if m < weakest_val:
                weakest_val = m
                weakest = kg.get_concept_name(cid)

        # Get root cause from latest diagnosis
        root_cause = None
        latest_diag = (
            db.query(Diagnosis)
            .options(joinedload(Diagnosis.root_concept))
            .filter(Diagnosis.student_id == s.id)
            .order_by(Diagnosis.created_at.desc())
            .first()
        )
        if latest_diag:
            root_cause = latest_diag.root_concept.name

        # Status
        needs_attention = overall_mastery < 50 or (latest_score is not None and latest_score < 50)
        if needs_attention:
            attention_count += 1

        status = "needs_attention" if needs_attention else "improving" if overall_mastery < 75 else "on_track"

        entry = {
            "student_id": s.id,
            "student_name": s.user.name,
            "email": s.user.email,
            "class_name": s.class_name,
            "latest_score": latest_score,
            "overall_mastery": overall_mastery,
            "weakest_concept": weakest,
            "root_cause": root_cause,
            "status": status,
        }
        student_data.append(entry)
        if needs_attention:
            attention_students.append(entry)

    avg_score = round(sum(all_scores) / len(all_scores), 1) if all_scores else 0
    avg_mastery = round(sum(all_mastery) / len(all_mastery), 1) if all_mastery else 0

    # Concept heatmap
    heatmap = []
    for c in concepts:
        struggling = 0
        concept_mastery_vals = []
        for s in students:
            mastery_map = kg._calculate_student_mastery(s.id)
            m = mastery_map.get(c.id)
            if m is not None:
                concept_mastery_vals.append(m)
                if m < 50:
                    struggling += 1

        avg_cm = round(sum(concept_mastery_vals) / len(concept_mastery_vals), 1) if concept_mastery_vals else 0

        severity = "critical" if struggling > total_students * 0.5 else "warning" if struggling > total_students * 0.25 else "good"

        heatmap.append({
            "concept_name": c.name,
            "concept_id": c.id,
            "struggling_count": struggling,
            "total_students": total_students,
            "average_mastery": avg_cm,
            "severity": severity,
        })

    # Recent activity
    recent_assessments = (
        db.query(Assessment)
        .options(joinedload(Assessment.student).joinedload(Student.user))
        .filter(Assessment.status == "completed")
        .order_by(Assessment.created_at.desc())
        .limit(10)
        .all()
    )

    recent_activity = [
        {
            "type": "assessment",
            "student_name": a.student.user.name,
            "detail": f"Scored {a.score}% on {a.title}",
            "date": a.created_at.isoformat() if a.created_at else None,
        }
        for a in recent_assessments
    ]

    total_assessments = db.query(Assessment).filter(Assessment.status == "completed").count()

    return {
        "overview": {
            "total_students": total_students,
            "average_score": avg_score,
            "average_mastery": avg_mastery,
            "students_needing_attention": attention_count,
            "total_assessments": total_assessments,
        },
        "concept_heatmap": heatmap,
        "attention_students": attention_students,
        "recent_activity": recent_activity,
    }


@router.get("/students")
def get_students(
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    """Get all students with overview data."""
    students = db.query(Student).options(joinedload(Student.user)).all()
    kg = KnowledgeGraph(db)

    result = []
    for s in students:
        mastery_map = kg._calculate_student_mastery(s.id)
        overall_mastery = round(sum(mastery_map.values()) / len(mastery_map), 1) if mastery_map else 0

        latest_assessment = (
            db.query(Assessment)
            .filter(Assessment.student_id == s.id, Assessment.status == "completed")
            .order_by(Assessment.created_at.desc())
            .first()
        )

        weakest = None
        weakest_val = 101
        for cid, m in mastery_map.items():
            if m < weakest_val:
                weakest_val = m
                weakest = kg.get_concept_name(cid)

        root_cause = None
        latest_diag = (
            db.query(Diagnosis)
            .options(joinedload(Diagnosis.root_concept))
            .filter(Diagnosis.student_id == s.id)
            .order_by(Diagnosis.created_at.desc())
            .first()
        )
        if latest_diag:
            root_cause = latest_diag.root_concept.name

        needs_attention = overall_mastery < 50
        status = "needs_attention" if needs_attention else "improving" if overall_mastery < 75 else "on_track"

        result.append({
            "student_id": s.id,
            "student_name": s.user.name,
            "email": s.user.email,
            "class_name": s.class_name,
            "latest_score": latest_assessment.score if latest_assessment else None,
            "overall_mastery": overall_mastery,
            "weakest_concept": weakest,
            "root_cause": root_cause,
            "status": status,
        })

    return result


@router.get("/student/{student_id}")
def get_student_detail(
    student_id: int,
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    """Get detailed view of a specific student."""
    student = (
        db.query(Student)
        .options(joinedload(Student.user))
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    kg = KnowledgeGraph(db)
    mastery_map = kg._calculate_student_mastery(student.id)

    # Assessments
    assessments = (
        db.query(Assessment)
        .filter(Assessment.student_id == student.id)
        .order_by(Assessment.created_at.desc())
        .all()
    )

    assessment_data = [
        {
            "id": a.id,
            "title": a.title,
            "score": a.score,
            "total_questions": a.total_questions,
            "status": a.status,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in assessments
    ]

    # Diagnoses
    diagnoses = (
        db.query(Diagnosis)
        .options(joinedload(Diagnosis.root_concept))
        .filter(Diagnosis.student_id == student.id)
        .order_by(Diagnosis.created_at.desc())
        .all()
    )

    diagnosis_data = [
        {
            "id": d.id,
            "assessment_id": d.assessment_id,
            "root_cause": d.root_concept.name,
            "confidence": d.confidence,
            "reason": d.reason,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in diagnoses
    ]

    # Interventions
    interventions = (
        db.query(Intervention)
        .options(joinedload(Intervention.concept))
        .filter(Intervention.student_id == student.id)
        .order_by(Intervention.created_at.desc())
        .all()
    )

    intervention_data = [
        {
            "id": iv.id,
            "concept": iv.concept.name,
            "recommendation": iv.recommendation,
            "completed": iv.completed,
            "created_at": iv.created_at.isoformat() if iv.created_at else None,
        }
        for iv in interventions
    ]

    # Retests
    retests = (
        db.query(Retest)
        .filter(Retest.student_id == student.id)
        .order_by(Retest.created_at.desc())
        .all()
    )

    retest_data = [
        {
            "id": r.id,
            "score": r.score,
            "total_questions": r.total_questions,
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in retests
    ]

    # Concept mastery
    concepts = db.query(Concept).all()
    concept_mastery = [
        {
            "concept_name": c.name,
            "concept_id": c.id,
            "mastery": mastery_map.get(c.id, 0),
            "status": "strong" if mastery_map.get(c.id, 0) >= 75 else "moderate" if mastery_map.get(c.id, 0) >= 50 else "weak",
        }
        for c in concepts
    ]

    # Learning progress
    progress = []
    cumulative_correct = 0
    cumulative_total = 0
    for a in sorted(assessments, key=lambda x: x.created_at or ""):
        if a.status == "completed":
            cumulative_correct += (a.correct_count or 0)
            cumulative_total += (a.total_questions or 0)
            m = round((cumulative_correct / cumulative_total) * 100, 1) if cumulative_total > 0 else 0
            progress.append({
                "date": a.created_at.isoformat() if a.created_at else None,
                "score": a.score,
                "mastery": m,
            })

    overall_mastery = round(sum(mastery_map.values()) / len(mastery_map), 1) if mastery_map else 0

    return {
        "student_id": student.id,
        "student_name": student.user.name,
        "email": student.user.email,
        "class_name": student.class_name,
        "overall_mastery": overall_mastery,
        "assessments": assessment_data,
        "diagnoses": diagnosis_data,
        "interventions": intervention_data,
        "retests": retest_data,
        "concept_mastery": concept_mastery,
        "learning_progress": progress,
    }


@router.get("/concepts")
def get_concepts(
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    """Get all concepts with class-wide mastery data."""
    concepts = db.query(Concept).order_by(Concept.difficulty_order).all()
    students = db.query(Student).all()
    kg = KnowledgeGraph(db)

    result = []
    for c in concepts:
        mastery_vals = []
        for s in students:
            mastery_map = kg._calculate_student_mastery(s.id)
            m = mastery_map.get(c.id)
            if m is not None:
                mastery_vals.append(m)

        avg = round(sum(mastery_vals) / len(mastery_vals), 1) if mastery_vals else 0
        struggling = sum(1 for m in mastery_vals if m < 50)

        result.append({
            "id": c.id,
            "name": c.name,
            "description": c.description,
            "average_mastery": avg,
            "struggling_count": struggling,
            "total_tested": len(mastery_vals),
        })

    return result
