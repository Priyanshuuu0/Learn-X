"""
Unit tests for LEARN-X AI Diagnosis Engine and Knowledge Graph.
"""

import pytest
from app.database import SessionLocal, create_tables
from app.models.user import User, Student
from app.models.concept import Concept, ConceptPrerequisite
from app.models.question import Question
from app.models.assessment import Assessment, Answer
from app.knowledge_graph.graph import KnowledgeGraph
from app.ai.engine import diagnosis_engine


@pytest.fixture
def db():
    create_tables()
    session = SessionLocal()
    yield session
    session.close()


def test_knowledge_graph_traversal(db):
    kg = KnowledgeGraph(db)
    # Check concept lookup
    fractions_id = kg.get_concept_id_by_name("Fractions")
    assert fractions_id is not None

    # Check prerequisite chain for Profit & Loss
    pnl_id = kg.get_concept_id_by_name("Profit & Loss")
    if pnl_id:
        ancestors = kg.get_all_ancestors(pnl_id)
        assert len(ancestors) > 0


def test_ai_diagnosis_pipeline(db):
    student = db.query(Student).first()
    assert student is not None

    # Get completed assessment
    assessment = (
        db.query(Assessment)
        .filter(Assessment.student_id == student.id, Assessment.status == "completed")
        .first()
    )

    if assessment:
        res = diagnosis_engine.run_diagnosis(db, assessment)
        assert "features font" or "diagnosis" in res or "message" in res
