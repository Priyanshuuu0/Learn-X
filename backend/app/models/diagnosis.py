"""Diagnosis, Intervention, Retest, and RetestAnswer models."""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)
    root_concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False)
    confidence = Column(Float, nullable=False)  # 0 to 100
    reason = Column(Text, nullable=False)
    detected_weaknesses = Column(Text, nullable=True)  # JSON string
    pattern_details = Column(Text, nullable=True)  # JSON string
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="diagnoses")
    assessment = relationship("Assessment", back_populates="diagnosis")
    root_concept = relationship("Concept")
    intervention = relationship("Intervention", back_populates="diagnosis", uselist=False)
    retests = relationship("Retest", back_populates="diagnosis")


class Intervention(Base):
    __tablename__ = "interventions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    diagnosis_id = Column(Integer, ForeignKey("diagnoses.id"), nullable=False)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False)
    recommendation = Column(Text, nullable=False)
    practice_questions = Column(Text, nullable=True)  # JSON string of question IDs
    learning_content = Column(Text, nullable=True)  # JSON string with explanations/examples
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

    student = relationship("Student", back_populates="interventions")
    diagnosis = relationship("Diagnosis", back_populates="intervention")
    concept = relationship("Concept")


class Retest(Base):
    __tablename__ = "retests"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    diagnosis_id = Column(Integer, ForeignKey("diagnoses.id"), nullable=False)
    intervention_id = Column(Integer, ForeignKey("interventions.id"), nullable=True)
    score = Column(Float, nullable=True)
    total_questions = Column(Integer, nullable=False, default=0)
    correct_count = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="pending")  # pending | completed
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    student = relationship("Student", back_populates="retests")
    diagnosis = relationship("Diagnosis", back_populates="retests")
    intervention = relationship("Intervention")
    answers = relationship("RetestAnswer", back_populates="retest", cascade="all, delete-orphan")


class RetestAnswer(Base):
    __tablename__ = "retest_answers"

    id = Column(Integer, primary_key=True, index=True)
    retest_id = Column(Integer, ForeignKey("retests.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    selected_answer = Column(String(1), nullable=True)
    is_correct = Column(Boolean, nullable=False, default=False)

    retest = relationship("Retest", back_populates="answers")
    question = relationship("Question")
