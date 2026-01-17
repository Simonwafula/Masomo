import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class LessonStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"


class QuestionType(str, enum.Enum):
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    FILL_IN_BLANK = "fill_in_blank"


class Lesson(Base):
    """Micro-lesson content for a concept."""
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False)
    title = Column(String(200), nullable=False)
    markdown_body = Column(Text, nullable=False)
    language = Column(String(10), default="en")  # en, sw
    status = Column(Enum(LessonStatus), default=LessonStatus.DRAFT)
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    concept = relationship("Concept", back_populates="lessons")


class Question(Base):
    """Assessment question."""
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    grade_id = Column(Integer, ForeignKey("grades.id"), nullable=False)
    question_type = Column(Enum(QuestionType), default=QuestionType.MULTIPLE_CHOICE)
    difficulty = Column(Integer, default=5)  # 1-10 scale
    stem = Column(Text, nullable=False)  # Question text
    options = Column(JSON, nullable=True)  # For multiple choice: ["A", "B", "C", "D"]
    correct_answer = Column(String(500), nullable=False)
    solution_explanation = Column(Text, nullable=True)
    language = Column(String(10), default="en")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    subject = relationship("Subject", back_populates="questions")
    grade = relationship("Grade", back_populates="questions")
    question_concepts = relationship("QuestionConcept", back_populates="question")
    assessment_items = relationship("AssessmentItem", back_populates="question")
    attempts = relationship("Attempt", back_populates="question")


class QuestionConcept(Base):
    """Many-to-many relationship between questions and concepts (1-3 concepts per question)."""
    __tablename__ = "question_concepts"

    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False)
    is_primary = Column(Integer, default=1)  # 1 = primary concept, 0 = secondary
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    question = relationship("Question", back_populates="question_concepts")
    concept = relationship("Concept", back_populates="question_concepts")
