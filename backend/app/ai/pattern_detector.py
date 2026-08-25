"""
Pattern Detector — Stage 2 of the AI Diagnosis Pipeline.

Identifies recurring mistake patterns across concepts:
- Cascade failures (errors spanning prerequisite chains)
- Repeated mistake types
- Difficulty anomalies (failing easy questions = fundamental gap)
"""

from app.knowledge_graph.graph import KnowledgeGraph


class PatternDetector:
    """Detects error patterns from extracted features."""

    def detect(self, features: dict, knowledge_graph: KnowledgeGraph) -> list[dict]:
        """
        Detect patterns from extracted features.

        Returns list of patterns, each with:
            - pattern_type: str
            - description: str
            - affected_concepts: list[str]
            - evidence_score: float (0-1)
            - related_concept_ids: list[int]
        """
        patterns = []

        # 1. Cascade failure detection
        cascade = self._detect_cascade_failures(features, knowledge_graph)
        if cascade:
            patterns.append(cascade)

        # 2. Repeated mistake type pattern
        mistake_pattern = self._detect_mistake_type_pattern(features)
        if mistake_pattern:
            patterns.append(mistake_pattern)

        # 3. Difficulty anomaly detection
        difficulty_pattern = self._detect_difficulty_anomaly(features)
        if difficulty_pattern:
            patterns.append(difficulty_pattern)

        # 4. Prerequisite failure pattern
        prereq_pattern = self._detect_prerequisite_failure(features, knowledge_graph)
        if prereq_pattern:
            patterns.append(prereq_pattern)

        return patterns

    def _detect_cascade_failures(self, features: dict, kg: KnowledgeGraph) -> dict | None:
        """Detect errors spanning a prerequisite chain."""
        concept_errors = features["concept_errors"]

        # Find concepts with error rate > 40%
        weak_concepts = [
            cid for cid, stats in concept_errors.items()
            if stats["error_rate"] > 40 and stats["total"] >= 1
        ]

        if len(weak_concepts) < 2:
            return None

        # Check if weak concepts share prerequisite relationships
        chains_found = []
        for cid in weak_concepts:
            descendants = kg.get_all_descendants(cid)
            connected = [d for d in descendants if d in weak_concepts]
            if connected:
                chain = [kg.get_concept_name(cid)] + [kg.get_concept_name(d) for d in connected]
                chains_found.append(chain)

        if not chains_found:
            # Check if they share common ancestors
            for i, c1 in enumerate(weak_concepts):
                for c2 in weak_concepts[i + 1:]:
                    a1 = set(kg.get_all_ancestors(c1))
                    a2 = set(kg.get_all_ancestors(c2))
                    common = a1.intersection(a2)
                    if common:
                        chains_found.append([
                            kg.get_concept_name(c1),
                            kg.get_concept_name(c2),
                        ])

        if not chains_found:
            return None

        all_affected = set()
        for chain in chains_found:
            all_affected.update(chain)

        evidence = min(1.0, len(weak_concepts) / max(len(concept_errors), 1) * 1.5)

        return {
            "pattern_type": "cascade_failure",
            "description": (
                f"Errors detected across related concepts in the prerequisite chain: "
                f"{', '.join(all_affected)}. This suggests a foundational gap in a shared "
                f"prerequisite concept."
            ),
            "affected_concepts": list(all_affected),
            "evidence_score": round(evidence, 2),
            "related_concept_ids": weak_concepts,
        }

    def _detect_mistake_type_pattern(self, features: dict) -> dict | None:
        """Detect if one mistake type dominates."""
        mistake_types = features["mistake_types"]
        if not mistake_types:
            return None

        total_mistakes = sum(mistake_types.values())
        if total_mistakes < 2:
            return None

        dominant_type = max(mistake_types, key=mistake_types.get)
        dominant_count = mistake_types[dominant_type]
        ratio = dominant_count / total_mistakes

        if ratio < 0.5:
            return None

        type_descriptions = {
            "conceptual": "conceptual understanding errors, suggesting gaps in fundamental concept knowledge",
            "computational": "computational/calculation errors, suggesting procedural difficulties",
            "application": "application errors, suggesting difficulty applying concepts to problems",
        }

        desc = type_descriptions.get(dominant_type, f"{dominant_type} errors")

        # Find which concepts have this mistake type
        affected = []
        for cid, stats in features["concept_errors"].items():
            if dominant_type in stats.get("mistake_types", {}):
                affected.append(stats["concept_name"])

        return {
            "pattern_type": "dominant_mistake_type",
            "description": (
                f"{int(ratio * 100)}% of errors are {desc}. "
                f"Affected concepts: {', '.join(affected)}."
            ),
            "affected_concepts": affected,
            "evidence_score": round(ratio * 0.8, 2),
            "related_concept_ids": [
                cid for cid, stats in features["concept_errors"].items()
                if dominant_type in stats.get("mistake_types", {})
            ],
        }

    def _detect_difficulty_anomaly(self, features: dict) -> dict | None:
        """Detect failing easy questions (signals fundamental gap)."""
        difficulty_errors = features["difficulty_errors"]
        easy_stats = difficulty_errors.get("easy", {})

        if not easy_stats or easy_stats.get("total", 0) == 0:
            return None

        easy_error_rate = easy_stats["error_rate"]

        if easy_error_rate < 30:
            return None

        # Find concepts where easy questions were missed
        affected = []
        for detail in features["question_details"]:
            if detail["difficulty"] == "easy" and not detail["is_correct"]:
                if detail["concept_name"] not in affected:
                    affected.append(detail["concept_name"])

        return {
            "pattern_type": "difficulty_anomaly",
            "description": (
                f"Student is failing {easy_error_rate}% of easy questions, "
                f"indicating potential foundational gaps rather than advanced-level struggles. "
                f"Affected: {', '.join(affected)}."
            ),
            "affected_concepts": affected,
            "evidence_score": round(min(easy_error_rate / 100, 1.0) * 0.9, 2),
            "related_concept_ids": [],
        }

    def _detect_prerequisite_failure(self, features: dict, kg: KnowledgeGraph) -> dict | None:
        """Detect if errors in higher concepts trace to prerequisite failures."""
        concept_errors = features["concept_errors"]

        prereq_evidence = {}

        for cid, stats in concept_errors.items():
            if stats["error_rate"] < 30:
                continue

            # Check if this concept's prerequisite is also weak
            prereqs = kg.get_prerequisites(cid)
            for prereq_id in prereqs:
                if prereq_id in concept_errors:
                    prereq_stats = concept_errors[prereq_id]
                    if prereq_stats["error_rate"] > 30:
                        prereq_name = kg.get_concept_name(prereq_id)
                        if prereq_name not in prereq_evidence:
                            prereq_evidence[prereq_name] = {
                                "prereq_id": prereq_id,
                                "dependent_concepts": [],
                                "total_dependent_errors": 0,
                            }
                        prereq_evidence[prereq_name]["dependent_concepts"].append(
                            stats["concept_name"]
                        )
                        prereq_evidence[prereq_name]["total_dependent_errors"] += stats["errors"]

        if not prereq_evidence:
            return None

        # Find the prerequisite with most dependent failures
        worst_prereq = max(prereq_evidence, key=lambda p: len(prereq_evidence[p]["dependent_concepts"]))
        info = prereq_evidence[worst_prereq]

        return {
            "pattern_type": "prerequisite_failure",
            "description": (
                f"Weakness in '{worst_prereq}' is likely causing errors in dependent concepts: "
                f"{', '.join(info['dependent_concepts'])}. Strengthening '{worst_prereq}' "
                f"may improve performance across these topics."
            ),
            "affected_concepts": [worst_prereq] + info["dependent_concepts"],
            "evidence_score": round(
                min(1.0, len(info["dependent_concepts"]) / 3 * 0.9), 2
            ),
            "related_concept_ids": [info["prereq_id"]],
        }
