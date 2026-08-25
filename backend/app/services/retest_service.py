"""Re-test service: create and evaluate re-tests after interventions."""

import json
from sqlalchemy.orm import Session, joinedload
from app.models.question import Question
from app.models.diagnosis import Diagnosis, Intervention, Retest, RetestAnswer
from app.models.assessment import Assessment


def start_retest(db: Session, student_id: int, diagnosis_id: int) -> dict:
    """Create a re-test focused on the diagnosed root concept."""
    diagnosis = (
        db.query(Diagnosis)
        .options(joinedload(Diagnosis.root_concept))
        .filter(Diagnosis.id == diagnosis_id, Diagnosis.student_id == student_id)
        .first()
    )

    if not diagnosis:
        return {"error": "Diagnosis not found"}

    # Get intervention
    intervention = (
        db.query(Intervention)
        .filter(Intervention.diagnosis_id == diagnosis_id)
        .first()
    )

    # Get questions for the root concept
    questions = (
        db.query(Question)
        .filter(Question.concept_id == diagnosis.root_concept_id)
        .order_by(Question.difficulty)
        .limit(5)
        .all()
    )

    if not questions:
        return {"error": "No questions available for re-test"}

    # Create retest
    retest = Retest(
        student_id=student_id,
        diagnosis_id=diagnosis_id,
        intervention_id=intervention.id if intervention else None,
        total_questions=len(questions),
        status="pending",
    )
    db.add(retest)
    db.commit()
    db.refresh(retest)

    return {
        "retest_id": retest.id,
        "diagnosis_id": diagnosis_id,
        "concept_name": diagnosis.root_concept.name,
        "total_questions": len(questions),
        "questions": [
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
        ],
    }


def submit_retest(db: Session, retest_id: int, student_id: int, answers_data: list[dict]) -> dict:
    """Submit re-test answers and calculate improvement."""
    retest = (
        db.query(Retest)
        .options(joinedload(Retest.diagnosis).joinedload(Diagnosis.root_concept))
        .filter(Retest.id == retest_id, Retest.student_id == student_id)
        .first()
    )

    if not retest:
        return {"error": "Re-test not found"}

    if retest.status == "completed":
        return {"error": "Re-test already submitted"}

    correct_count = 0

    for ans_data in answers_data:
        question = db.query(Question).filter(Question.id == ans_data["question_id"]).first()
        if not question:
            continue

        is_correct = ans_data["selected_answer"].lower() == question.correct_answer.lower()
        if is_correct:
            correct_count += 1

        retest_answer = RetestAnswer(
            retest_id=retest_id,
            question_id=question.id,
            selected_answer=ans_data["selected_answer"],
            is_correct=is_correct,
        )
        db.add(retest_answer)

    total = len(answers_data)
    retest.correct_count = correct_count
    retest.total_questions = total
    retest.score = round((correct_count / total) * 100, 1) if total > 0 else 0
    retest.status = "completed"

    # Mark intervention as completed if exists
    if retest.intervention_id:
        intervention = db.query(Intervention).filter(Intervention.id == retest.intervention_id).first()
        if intervention:
            from datetime import datetime, timezone
            intervention.completed = True
            intervention.completed_at = datetime.now(timezone.utc)

    db.commit()

    return get_improvement(db, retest_id, student_id)


def get_improvement(db: Session, retest_id: int, student_id: int) -> dict:
    """Compare before/after scores to show improvement."""
    retest = (
        db.query(Retest)
        .options(
            joinedload(Retest.diagnosis)
            .joinedload(Diagnosis.root_concept),
            joinedload(Retest.diagnosis)
            .joinedload(Diagnosis.assessment),
        )
        .filter(Retest.id == retest_id, Retest.student_id == student_id)
        .first()
    )

    if not retest:
        return {"error": "Re-test not found"}

    diagnosis = retest.diagnosis
    assessment = diagnosis.assessment
    root_concept = diagnosis.root_concept

    # Calculate before score on root concept questions
    before_correct = 0
    before_total = 0
    for answer in assessment.answers:
        if answer.question.concept_id == root_concept.id:
            before_total += 1
            if answer.is_correct:
                before_correct += 1

    before_score = round((before_correct / before_total) * 100, 1) if before_total > 0 else 0
    after_score = retest.score or 0

    improvement = round(after_score - before_score, 1)

    if improvement > 10:
        status = "improved"
    elif improvement < -10:
        status = "declined"
    else:
        status = "unchanged"

    # Check for remaining weaknesses
    remaining = []
    weaknesses = json.loads(diagnosis.detected_weaknesses) if diagnosis.detected_weaknesses else []
    for w in weaknesses:
        if w["concept_name"] != root_concept.name and w["severity"] in ("high", "medium"):
            remaining.append(w["concept_name"])

    # Get student name
    from app.models.user import Student
    student = db.query(Student).options(joinedload(Student.user)).filter(Student.id == student_id).first()
    student_name = student.user.name if student else "Student"

    return {
        "student_name": student_name,
        "root_concept": root_concept.name,
        "before_score": before_score,
        "after_score": after_score,
        "improvement": improvement,
        "before_correct": before_correct,
        "before_total": before_total,
        "after_correct": retest.correct_count,
        "after_total": retest.total_questions,
        "concept_mastery_before": before_score,
        "concept_mastery_after": after_score,
        "mastery_improvement": improvement,
        "status": status,
        "remaining_weaknesses": remaining,
        "details": {
            "retest_id": retest.id,
            "assessment_id": assessment.id,
            "diagnosis_id": diagnosis.id,
            "root_concept_id": root_concept.id,
        },
    }
