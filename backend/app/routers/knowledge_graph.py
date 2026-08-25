"""Knowledge graph router: concept graph and student-annotated views."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.services.auth_service import get_current_user
from app.knowledge_graph.graph import KnowledgeGraph

router = APIRouter(prefix="/api/knowledge-graph", tags=["Knowledge Graph"])


@router.get("")
def get_graph(db: Session = Depends(get_db)):
    """Get the full concept knowledge graph."""
    kg = KnowledgeGraph(db)
    return kg.to_graph_data()


@router.get("/student/{student_id}")
def get_student_graph(
    student_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get knowledge graph annotated with student mastery data."""
    kg = KnowledgeGraph(db)
    return kg.to_student_graph_data(student_id)


@router.get("/my-graph")
def get_my_graph(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get knowledge graph for the current logged-in student."""
    from app.models.user import Student
    student = db.query(Student).filter(Student.user_id == current_user.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    kg = KnowledgeGraph(db)
    return kg.to_student_graph_data(student.id)
