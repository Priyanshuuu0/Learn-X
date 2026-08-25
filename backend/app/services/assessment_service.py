"""Assessment service: create, submit, and score assessments."""

from sqlalchemy.orm import Session, joinedload
from app.models.assessment import Assessment, Answer
from app.models.question import Question
from app.models.user import Student


def start_assessment(db: Session, student_id: int, title: str = "Mathematics Assessment") -> dict:
    """Create a new assessment and assign questions."""
    # Get a mix of questions across all concepts
    questions = (
        db.query(Question)
        .order_by(Question.concept_id, Question.difficulty)
        .all()
    )

    if not questions:
        return {"error": "No questions available"}

    # Select up to 20 questions, distributed across concepts
    from collections import defaultdict
    by_concept = defaultdict(list)
    for q in questions:
        by_concept[q.concept_id].append(q)

    selected = []
    # Take 4 questions per concept (20 total for 5 concepts)
    for concept_id in sorted(by_concept.keys()):
        concept_qs = by_concept[concept_id]
        selected.extend(concept_qs[:4])

    if len(selected) > 20:
        selected = selected[:20]

    assessment = Assessment(
        student_id=student_id,
        title=title,
        total_questions=len(selected),
        status="in_progress",
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    return {
        "assessment_id": assessment.id,
        "title": assessment.title,
        "total_questions": len(selected),
        "questions": [
            {
                "id": q.id,
                "question_text": q.question_text,
                "option_a": q.option_a,
                "option_b": q.option_b,
                "option_c": q.option_c,
                "option_d": q.option_d,
                "concept_name": q.concept.name if q.concept else None,
                "difficulty": q.difficulty,
            }
            for q in selected
        ],
    }


def submit_assessment(
    db: Session, assessment_id: int, student_id: int, answers_data: list[dict]
) -> dict:
    """Submit answers and calculate score."""
    assessment = (
        db.query(Assessment)
        .filter(Assessment.id == assessment_id, Assessment.student_id == student_id)
        .first()
    )

    if not assessment:
        return {"error": "Assessment not found"}

    if assessment.status == "completed":
        return {"error": "Assessment already submitted"}

    correct_count = 0
    answer_results = []

    for ans_data in answers_data:
        question = db.query(Question).filter(Question.id == ans_data["question_id"]).first()
        if not question:
            continue

        is_correct = ans_data["selected_answer"].lower() == question.correct_answer.lower()
        if is_correct:
            correct_count += 1

        answer = Answer(
            assessment_id=assessment_id,
            question_id=question.id,
            selected_answer=ans_data["selected_answer"],
            is_correct=is_correct,
            mistake_type=None if is_correct else question.mistake_type,
        )
        db.add(answer)

        answer_results.append({
            "question_id": question.id,
            "question_text": question.question_text,
            "selected_answer": ans_data["selected_answer"],
            "correct_answer": question.correct_answer,
            "is_correct": is_correct,
            "concept_name": question.concept.name if question.concept else "Unknown",
            "explanation": question.explanation,
            "mistake_type": None if is_correct else question.mistake_type,
        })

    # Update assessment
    total = len(answers_data)
    assessment.correct_count = correct_count
    assessment.total_questions = total
    assessment.score = round((correct_count / total) * 100, 1) if total > 0 else 0
    assessment.status = "completed"
    db.commit()

    # Calculate per-concept scores
    concept_scores = {}
    for ar in answer_results:
        cn = ar["concept_name"]
        if cn not in concept_scores:
            concept_scores[cn] = {"concept_name": cn, "correct": 0, "total": 0}
        concept_scores[cn]["total"] += 1
        if ar["is_correct"]:
            concept_scores[cn]["correct"] += 1

    for cs in concept_scores.values():
        cs["score"] = round((cs["correct"] / cs["total"]) * 100, 1) if cs["total"] > 0 else 0

    return {
        "assessment_id": assessment.id,
        "title": assessment.title,
        "score": assessment.score,
        "total_questions": total,
        "correct_count": correct_count,
        "answers": answer_results,
        "concept_scores": list(concept_scores.values()),
        "status": "completed",
    }


def get_assessment_results(db: Session, assessment_id: int, student_id: int) -> dict | None:
    """Get results for a completed assessment."""
    assessment = (
        db.query(Assessment)
        .options(
            joinedload(Assessment.answers).joinedload(Answer.question).joinedload(Question.concept)
        )
        .filter(Assessment.id == assessment_id, Assessment.student_id == student_id)
        .first()
    )

    if not assessment:
        return None

    answer_results = []
    concept_scores = {}

    for answer in assessment.answers:
        q = answer.question
        cn = q.concept.name if q.concept else "Unknown"

        answer_results.append({
            "question_id": q.id,
            "question_text": q.question_text,
            "selected_answer": answer.selected_answer,
            "correct_answer": q.correct_answer,
            "is_correct": answer.is_correct,
            "concept_name": cn,
            "explanation": q.explanation,
            "mistake_type": answer.mistake_type,
        })

        if cn not in concept_scores:
            concept_scores[cn] = {"concept_name": cn, "correct": 0, "total": 0}
        concept_scores[cn]["total"] += 1
        if answer.is_correct:
            concept_scores[cn]["correct"] += 1

    for cs in concept_scores.values():
        cs["score"] = round((cs["correct"] / cs["total"]) * 100, 1) if cs["total"] > 0 else 0

    return {
        "assessment_id": assessment.id,
        "title": assessment.title,
        "score": assessment.score,
        "total_questions": assessment.total_questions,
        "correct_count": assessment.correct_count,
        "answers": answer_results,
        "concept_scores": list(concept_scores.values()),
        "status": assessment.status,
        "created_at": assessment.created_at.isoformat() if assessment.created_at else None,
    }
