"""Assessment and Answer models."""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    title = Column(String(200), nullable=False, default="Mathematics Assessment")
    score = Column(Float, nullable=True)  # Percentage score
    total_questions = Column(Integer, nullable=False, default=0)
    correct_count = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="in_progress")  # in_progress | completed
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="assessments")
    answers = relationship("Answer", back_populates="assessment", cascade="all, delete-orphan")
    diagnosis = relationship("Diagnosis", back_populates="assessment", uselist=False)


class Answer(Base):
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    selected_answer = Column(String(1), nullable=True)  # a, b, c, d or null if unanswered
    is_correct = Column(Boolean, nullable=False, default=False)
    mistake_type = Column(String(50), nullable=True)

    assessment = relationship("Assessment", back_populates="answers")
    question = relationship("Question")
