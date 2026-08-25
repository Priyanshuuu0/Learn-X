"""Question model with concept and prerequisite metadata."""

from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text, nullable=False)
    option_a = Column(String(500), nullable=False)
    option_b = Column(String(500), nullable=False)
    option_c = Column(String(500), nullable=False)
    option_d = Column(String(500), nullable=False)
    correct_answer = Column(String(1), nullable=False)  # a, b, c, or d
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False)
    prerequisite_concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=True)
    difficulty = Column(String(20), nullable=False, default="medium")  # easy, medium, hard
    mistake_type = Column(String(50), nullable=False, default="conceptual")  # conceptual, computational, application
    explanation = Column(Text, nullable=True)

    concept = relationship("Concept", foreign_keys=[concept_id], back_populates="questions")
    prerequisite_concept = relationship("Concept", foreign_keys=[prerequisite_concept_id])
