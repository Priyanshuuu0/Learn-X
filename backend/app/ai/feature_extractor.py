"""
Feature Extractor — Stage 1 of the AI Diagnosis Pipeline.

Extracts structured features from raw assessment answer data:
- Error frequency and rate per concept
- Mistake type distribution
- Difficulty-weighted error signals
"""

from app.models.assessment import Assessment, Answer
from app.models.question import Question


class FeatureExtractor:
    """Extracts diagnostic features from assessment answers."""

    def extract(self, assessment: Assessment) -> dict:
        """
        Extract features from a completed assessment.

        Returns:
            dict with keys:
                - concept_errors: {concept_id: {correct, total, errors, error_rate}}
                - mistake_types: {mistake_type: count}
                - difficulty_errors: {difficulty: {correct, total, error_rate}}
                - total_score: float (0-100)
                - question_details: list of per-question analysis
        """
        answers = assessment.answers
        if not answers:
            return self._empty_features()

        concept_stats: dict[int, dict] = {}
        mistake_types: dict[str, int] = {}
        difficulty_stats: dict[str, dict] = {}
        question_details = []

        for answer in answers:
            q: Question = answer.question
            concept_id = q.concept_id

            # Per-concept stats
            if concept_id not in concept_stats:
                concept_stats[concept_id] = {
                    "concept_id": concept_id,
                    "concept_name": q.concept.name if q.concept else "Unknown",
                    "correct": 0,
                    "total": 0,
                    "errors": 0,
                    "error_rate": 0.0,
                    "mistake_types": {},
                    "difficulties": [],
                    "prerequisite_id": q.prerequisite_concept_id,
                }

            concept_stats[concept_id]["total"] += 1

            if answer.is_correct:
                concept_stats[concept_id]["correct"] += 1
            else:
                concept_stats[concept_id]["errors"] += 1
                mt = answer.mistake_type or q.mistake_type or "unknown"
                concept_stats[concept_id]["mistake_types"][mt] = (
                    concept_stats[concept_id]["mistake_types"].get(mt, 0) + 1
                )
                mistake_types[mt] = mistake_types.get(mt, 0) + 1

            concept_stats[concept_id]["difficulties"].append(q.difficulty)

            # Per-difficulty stats
            diff = q.difficulty
            if diff not in difficulty_stats:
                difficulty_stats[diff] = {"correct": 0, "total": 0, "error_rate": 0.0}
            difficulty_stats[diff]["total"] += 1
            if answer.is_correct:
                difficulty_stats[diff]["correct"] += 1

            question_details.append({
                "question_id": q.id,
                "concept_id": concept_id,
                "concept_name": q.concept.name if q.concept else "Unknown",
                "prerequisite_id": q.prerequisite_concept_id,
                "difficulty": q.difficulty,
                "mistake_type": q.mistake_type,
                "is_correct": answer.is_correct,
                "selected": answer.selected_answer,
                "correct_answer": q.correct_answer,
            })

        # Calculate rates
        for cid in concept_stats:
            total = concept_stats[cid]["total"]
            if total > 0:
                concept_stats[cid]["error_rate"] = round(
                    concept_stats[cid]["errors"] / total * 100, 1
                )

        for diff in difficulty_stats:
            total = difficulty_stats[diff]["total"]
            if total > 0:
                errors = total - difficulty_stats[diff]["correct"]
                difficulty_stats[diff]["error_rate"] = round(errors / total * 100, 1)

        total_q = len(answers)
        correct_q = sum(1 for a in answers if a.is_correct)
        total_score = round((correct_q / total_q) * 100, 1) if total_q > 0 else 0

        return {
            "concept_errors": concept_stats,
            "mistake_types": mistake_types,
            "difficulty_errors": difficulty_stats,
            "total_score": total_score,
            "total_questions": total_q,
            "correct_count": correct_q,
            "question_details": question_details,
        }

    def _empty_features(self) -> dict:
        return {
            "concept_errors": {},
            "mistake_types": {},
            "difficulty_errors": {},
            "total_score": 0,
            "total_questions": 0,
            "correct_count": 0,
            "question_details": [],
        }
