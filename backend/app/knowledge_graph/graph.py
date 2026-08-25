"""
Knowledge Graph implementation for concept prerequisite relationships.

Provides graph traversal, ancestor/descendant queries, and student-annotated
graph data for visualization.
"""

from sqlalchemy.orm import Session
from app.models.concept import Concept, ConceptPrerequisite
from app.models.assessment import Assessment, Answer
from app.models.question import Question


class KnowledgeGraph:
    """In-memory graph built from database concept relationships."""

    def __init__(self, db: Session):
        self.db = db
        self.adjacency: dict[int, list[int]] = {}  # concept_id -> list of prerequisite_ids
        self.reverse_adjacency: dict[int, list[int]] = {}  # concept_id -> list of dependent_ids
        self.concepts: dict[int, dict] = {}
        self._build()

    def _build(self):
        """Build graph from database."""
        concepts = self.db.query(Concept).all()
        for c in concepts:
            self.concepts[c.id] = {
                "id": c.id,
                "name": c.name,
                "description": c.description,
                "difficulty_order": c.difficulty_order,
            }
            self.adjacency[c.id] = []
            self.reverse_adjacency[c.id] = []

        prereqs = self.db.query(ConceptPrerequisite).all()
        for p in prereqs:
            self.adjacency[p.concept_id].append(p.prerequisite_id)
            self.reverse_adjacency[p.prerequisite_id].append(p.concept_id)

    def get_prerequisites(self, concept_id: int) -> list[int]:
        """Get direct prerequisites of a concept."""
        return self.adjacency.get(concept_id, [])

    def get_dependents(self, concept_id: int) -> list[int]:
        """Get concepts that directly depend on this concept."""
        return self.reverse_adjacency.get(concept_id, [])

    def get_all_ancestors(self, concept_id: int) -> list[int]:
        """Get all transitive prerequisites (ancestors) via BFS."""
        visited = set()
        queue = list(self.adjacency.get(concept_id, []))
        while queue:
            current = queue.pop(0)
            if current not in visited:
                visited.add(current)
                queue.extend(self.adjacency.get(current, []))
        return list(visited)

    def get_all_descendants(self, concept_id: int) -> list[int]:
        """Get all concepts that transitively depend on this concept."""
        visited = set()
        queue = list(self.reverse_adjacency.get(concept_id, []))
        while queue:
            current = queue.pop(0)
            if current not in visited:
                visited.add(current)
                queue.extend(self.reverse_adjacency.get(current, []))
        return list(visited)

    def get_prerequisite_chain(self, concept_id: int) -> list[str]:
        """Get ordered prerequisite chain from root to concept."""
        chain = []
        visited = set()

        def _trace(cid):
            if cid in visited:
                return
            visited.add(cid)
            prereqs = self.adjacency.get(cid, [])
            for p in prereqs:
                _trace(p)
            chain.append(self.concepts[cid]["name"])

        _trace(concept_id)
        return chain

    def get_concept_name(self, concept_id: int) -> str:
        """Get concept name by ID."""
        return self.concepts.get(concept_id, {}).get("name", "Unknown")

    def get_concept_id_by_name(self, name: str) -> int | None:
        """Get concept ID by name."""
        for cid, info in self.concepts.items():
            if info["name"].lower() == name.lower():
                return cid
        return None

    def to_graph_data(self) -> dict:
        """Export graph as nodes + edges for frontend visualization."""
        nodes = []
        edges = []

        for cid, info in self.concepts.items():
            nodes.append({
                "id": cid,
                "name": info["name"],
                "description": info["description"],
                "difficulty_order": info["difficulty_order"],
            })

        prereqs = self.db.query(ConceptPrerequisite).all()
        for p in prereqs:
            edges.append({
                "source": p.prerequisite_id,
                "target": p.concept_id,
                "label": "prerequisite of",
            })

        return {"nodes": nodes, "edges": edges}

    def to_student_graph_data(self, student_id: int) -> dict:
        """Export graph annotated with student mastery data."""
        graph_data = self.to_graph_data()

        # Calculate mastery per concept from completed assessments
        mastery_map = self._calculate_student_mastery(student_id)

        # Find diagnosed root causes
        from app.models.diagnosis import Diagnosis
        diagnoses = (
            self.db.query(Diagnosis)
            .filter(Diagnosis.student_id == student_id)
            .all()
        )
        root_cause_ids = {d.root_concept_id for d in diagnoses}

        for node in graph_data["nodes"]:
            cid = node["id"]
            mastery = mastery_map.get(cid, None)
            node["mastery"] = mastery
            node["is_root_cause"] = cid in root_cause_ids

            if mastery is None:
                node["status"] = "untested"
            elif mastery >= 75:
                node["status"] = "strong"
            elif mastery >= 50:
                node["status"] = "moderate"
            else:
                node["status"] = "weak"

        return graph_data

    def _calculate_student_mastery(self, student_id: int) -> dict[int, float]:
        """Calculate per-concept mastery from all completed assessments."""
        from app.models.assessment import Assessment

        assessments = (
            self.db.query(Assessment)
            .filter(Assessment.student_id == student_id, Assessment.status == "completed")
            .all()
        )

        concept_correct: dict[int, int] = {}
        concept_total: dict[int, int] = {}

        for assessment in assessments:
            for answer in assessment.answers:
                q = answer.question
                cid = q.concept_id
                concept_total[cid] = concept_total.get(cid, 0) + 1
                if answer.is_correct:
                    concept_correct[cid] = concept_correct.get(cid, 0) + 1

        mastery = {}
        for cid in concept_total:
            correct = concept_correct.get(cid, 0)
            total = concept_total[cid]
            mastery[cid] = round((correct / total) * 100, 1) if total > 0 else 0

        return mastery

    def find_common_ancestor(self, concept_ids: list[int]) -> int | None:
        """Find the deepest common prerequisite for a set of weak concepts."""
        if not concept_ids:
            return None

        ancestor_sets = []
        for cid in concept_ids:
            ancestors = set(self.get_all_ancestors(cid))
            ancestors.add(cid)
            ancestor_sets.append(ancestors)

        common = ancestor_sets[0]
        for s in ancestor_sets[1:]:
            common = common.intersection(s)

        if not common:
            return None

        # Return the deepest (highest difficulty_order) common ancestor
        # that is NOT one of the weak concepts themselves
        candidates = common - set(concept_ids)
        if not candidates:
            # All common ancestors are the weak concepts themselves
            # Return the one with the lowest difficulty_order
            return min(concept_ids, key=lambda c: self.concepts[c]["difficulty_order"])

        return max(candidates, key=lambda c: self.concepts[c]["difficulty_order"])
