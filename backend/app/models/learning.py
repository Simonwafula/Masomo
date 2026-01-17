import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Boolean, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class AssessmentType(str, enum.Enum):
    DIAGNOSTIC = "diagnostic"
    PRACTICE = "practice"
    RETEST = "retest"


class Assessment(Base):
    """An assessment session (diagnostic, practice, or retest)."""
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    assessment_type = Column(String(20), nullable=False)  # diagnostic, practice, retest
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=True)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=True)  # For practice/retest
    status = Column(String(20), default="in_progress")  # in_progress, completed
    total_questions = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    score = Column(Float, nullable=True)  # Percentage score
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    items = relationship("AssessmentItem", back_populates="assessment")


class AssessmentItem(Base):
    """A question within an assessment."""
    __tablename__ = "assessment_items"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    order = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    assessment = relationship("Assessment", back_populates="items")
    question = relationship("Question", back_populates="assessment_items")


class Attempt(Base):
    """A student's attempt at answering a question."""
    __tablename__ = "attempts"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=True)
    response = Column(String(500), nullable=True)  # Student's answer
    is_correct = Column(Boolean, nullable=False)
    is_skip = Column(Boolean, default=False)  # "I don't know" option
    time_taken_seconds = Column(Integer, nullable=True)
    hint_used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    student = relationship("StudentProfile", back_populates="attempts")
    question = relationship("Question", back_populates="attempts")


class Mastery(Base):
    """Student's mastery level for a concept."""
    __tablename__ = "masteries"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False)
    mastery_score = Column(Float, default=0.0)  # 0.0 to 1.0
    confidence = Column(Float, default=0.0)  # 0.0 to 1.0 (consistency of performance)
    attempts_count = Column(Integer, default=0)
    correct_streak = Column(Integer, default=0)
    last_seen = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    student = relationship("StudentProfile", back_populates="masteries")
    concept = relationship("Concept", back_populates="masteries")
