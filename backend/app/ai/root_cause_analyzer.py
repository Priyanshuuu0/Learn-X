"""
Root Cause Analyzer — Stage 3 & 4 of the AI Diagnosis Pipeline.

Uses knowledge graph traversal + weighted scoring to identify the most
probable prerequisite concept causing downstream failures.

Scoring Formula:
    Root Cause Score = weighted_sum(
        error_frequency_score     * 0.30,
        prerequisite_coverage     * 0.30,
        mistake_type_consistency  * 0.20,
        difficulty_signal         * 0.20
    )
"""

from app.knowledge_graph.graph import KnowledgeGraph


class RootCauseAnalyzer:
    """Identifies and scores probable root cause concepts."""

    # Weights for confidence scoring
    WEIGHTS = {
        "error_frequency": 0.30,
        "prerequisite_coverage": 0.30,
        "mistake_type_consistency": 0.20,
        "difficulty_signal": 0.20,
    }

    def analyze(
        self,
        features: dict,
        patterns: list[dict],
        knowledge_graph: KnowledgeGraph,
    ) -> dict:
        """
        Identify the most probable root cause concept.

        Returns:
            dict with:
                - root_concept_id: int
                - root_concept_name: str
                - confidence: float (0-100)
                - confidence_label: str
                - reason: str
                - scoring_breakdown: dict
        """
        concept_errors = features["concept_errors"]

        # Find weak concepts (error_rate > 40%)
        weak_concept_ids = [
            cid for cid, stats in concept_errors.items()
            if stats["error_rate"] > 40 and stats["total"] >= 1
        ]

        if not weak_concept_ids:
            # Fallback: use concepts with any errors
            weak_concept_ids = [
                cid for cid, stats in concept_errors.items()
                if stats["errors"] > 0
            ]

        if not weak_concept_ids:
            return self._no_diagnosis()

        # Get candidate root causes: all ancestors of weak concepts + the weak concepts themselves
        candidates = self._get_candidates(weak_concept_ids, knowledge_graph)

        if not candidates:
            return self._no_diagnosis()

        # Score each candidate
        scored = []
        for candidate_id in candidates:
            score_breakdown = self._score_candidate(
                candidate_id, weak_concept_ids, features, patterns, knowledge_graph
            )
            total = sum(
                score_breakdown[k] * self.WEIGHTS[k]
                for k in self.WEIGHTS
            )
            scored.append({
                "concept_id": candidate_id,
                "concept_name": knowledge_graph.get_concept_name(candidate_id),
                "raw_score": total,
                "breakdown": score_breakdown,
            })

        # Sort by score descending
        scored.sort(key=lambda x: x["raw_score"], reverse=True)
        best = scored[0]

        # Convert raw score to confidence percentage (0-100)
        confidence = round(min(best["raw_score"] * 100, 99), 1)

        # Build explanation
        reason = self._build_reason(
            best, weak_concept_ids, features, knowledge_graph
        )

        confidence_label = self._get_confidence_label(confidence)

        return {
            "root_concept_id": best["concept_id"],
            "root_concept_name": best["concept_name"],
            "confidence": confidence,
            "confidence_label": confidence_label,
            "reason": reason,
            "scoring_breakdown": best["breakdown"],
            "all_candidates": scored[:5],  # Top 5 candidates
        }

    def _get_candidates(
        self, weak_concept_ids: list[int], kg: KnowledgeGraph
    ) -> list[int]:
        """Get candidate root causes from knowledge graph."""
        candidates = set()

        for cid in weak_concept_ids:
            # Add the concept itself
            candidates.add(cid)
            # Add all its prerequisites (ancestors)
            ancestors = kg.get_all_ancestors(cid)
            candidates.update(ancestors)

        return list(candidates)

    def _score_candidate(
        self,
        candidate_id: int,
        weak_concepts: list[int],
        features: dict,
        patterns: list[dict],
        kg: KnowledgeGraph,
    ) -> dict:
        """Score a candidate root cause across all dimensions."""
        concept_errors = features["concept_errors"]

        # 1. Error Frequency Score
        error_freq = self._calc_error_frequency(candidate_id, concept_errors, kg)

        # 2. Prerequisite Coverage Score
        prereq_coverage = self._calc_prerequisite_coverage(
            candidate_id, weak_concepts, kg
        )

        # 3. Mistake Type Consistency Score
        mistake_consistency = self._calc_mistake_consistency(
            candidate_id, features, kg
        )

        # 4. Difficulty Signal Score
        difficulty_signal = self._calc_difficulty_signal(
            candidate_id, features, kg
        )

        return {
            "error_frequency": round(error_freq, 3),
            "prerequisite_coverage": round(prereq_coverage, 3),
            "mistake_type_consistency": round(mistake_consistency, 3),
            "difficulty_signal": round(difficulty_signal, 3),
        }

    def _calc_error_frequency(
        self, candidate_id: int, concept_errors: dict, kg: KnowledgeGraph
    ) -> float:
        """How frequently errors occur in this concept and its dependents."""
        # Direct errors in the candidate concept
        direct_score = 0.0
        if candidate_id in concept_errors:
            stats = concept_errors[candidate_id]
            direct_score = stats["error_rate"] / 100

        # Errors in concepts that depend on this concept
        dependents = kg.get_all_descendants(candidate_id)
        dependent_errors = 0
        dependent_total = 0
        for dep_id in dependents:
            if dep_id in concept_errors:
                dependent_errors += concept_errors[dep_id]["errors"]
                dependent_total += concept_errors[dep_id]["total"]

        dependent_score = 0.0
        if dependent_total > 0:
            dependent_score = dependent_errors / dependent_total

        # Combine: direct errors matter, but dependent errors matter more
        # because they show the cascade effect
        return direct_score * 0.4 + dependent_score * 0.6

    def _calc_prerequisite_coverage(
        self, candidate_id: int, weak_concepts: list[int], kg: KnowledgeGraph
    ) -> float:
        """What fraction of weak concepts depend on this candidate?"""
        descendants = set(kg.get_all_descendants(candidate_id))
        # Include direct dependencies
        descendants.add(candidate_id)

        covered = sum(1 for wc in weak_concepts if wc in descendants)
        coverage = covered / max(len(weak_concepts), 1)

        return min(coverage, 1.0)

    def _calc_mistake_consistency(
        self, candidate_id: int, features: dict, kg: KnowledgeGraph
    ) -> float:
        """Are errors in dependent concepts consistently conceptual?"""
        dependents = set(kg.get_all_descendants(candidate_id))
        dependents.add(candidate_id)

        conceptual_errors = 0
        total_errors = 0

        for detail in features["question_details"]:
            if detail["concept_id"] in dependents and not detail["is_correct"]:
                total_errors += 1
                if detail["mistake_type"] == "conceptual":
                    conceptual_errors += 1

        if total_errors == 0:
            return 0.0

        # Conceptual errors suggest prerequisite gaps; others suggest different issues
        return conceptual_errors / total_errors

    def _calc_difficulty_signal(
        self, candidate_id: int, features: dict, kg: KnowledgeGraph
    ) -> float:
        """Are easy questions being missed? Strong signal of fundamental gap."""
        dependents = set(kg.get_all_descendants(candidate_id))
        dependents.add(candidate_id)

        easy_errors = 0
        easy_total = 0
        medium_errors = 0
        medium_total = 0

        for detail in features["question_details"]:
            if detail["concept_id"] in dependents:
                if detail["difficulty"] == "easy":
                    easy_total += 1
                    if not detail["is_correct"]:
                        easy_errors += 1
                elif detail["difficulty"] == "medium":
                    medium_total += 1
                    if not detail["is_correct"]:
                        medium_errors += 1

        # Failing easy questions is a stronger signal
        easy_signal = (easy_errors / easy_total) if easy_total > 0 else 0
        medium_signal = (medium_errors / medium_total) if medium_total > 0 else 0

        return easy_signal * 0.7 + medium_signal * 0.3

    def _get_confidence_label(self, confidence: float) -> str:
        if confidence >= 75:
            return "high"
        elif confidence >= 50:
            return "medium"
        else:
            return "low"

    def _build_reason(
        self,
        best_candidate: dict,
        weak_concepts: list[int],
        features: dict,
        kg: KnowledgeGraph,
    ) -> str:
        """Build a human-readable explanation of the diagnosis."""
        name = best_candidate["concept_name"]
        breakdown = best_candidate["breakdown"]

        weak_names = [kg.get_concept_name(wc) for wc in weak_concepts]

        # Count dependent weak concepts
        descendants = set(kg.get_all_descendants(best_candidate["concept_id"]))
        affected_weak = [wn for wc, wn in zip(weak_concepts, weak_names) if wc in descendants]

        parts = []
        parts.append(
            f"The student showed significant errors in: {', '.join(weak_names)}."
        )

        if affected_weak:
            parts.append(
                f"Analysis of the knowledge graph reveals that {', '.join(affected_weak)} "
                f"depend on '{name}' as a prerequisite concept."
            )

        if breakdown["error_frequency"] > 0.4:
            parts.append(
                f"High error frequency ({int(breakdown['error_frequency'] * 100)}%) "
                f"observed across '{name}' and its dependent concepts."
            )

        if breakdown["mistake_type_consistency"] > 0.5:
            parts.append(
                f"The majority of errors are conceptual in nature, suggesting "
                f"a gap in fundamental understanding rather than calculation mistakes."
            )

        if breakdown["difficulty_signal"] > 0.3:
            parts.append(
                f"The student is struggling with even basic-level questions, "
                f"indicating a foundational gap in the prerequisite chain."
            )

        parts.append(
            f"Probable root cause: strengthening '{name}' is likely to improve "
            f"performance across related topics."
        )

        return " ".join(parts)

    def _no_diagnosis(self) -> dict:
        return {
            "root_concept_id": None,
            "root_concept_name": None,
            "confidence": 0,
            "confidence_label": "low",
            "reason": "Insufficient data to determine a root cause. The student performed well across all tested concepts.",
            "scoring_breakdown": {},
            "all_candidates": [],
        }
