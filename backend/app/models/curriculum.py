from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class Curriculum(Base):
    """Top-level curriculum (e.g., CBC, 8-4-4)."""
    __tablename__ = "curricula"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)  # e.g., "CBC", "8-4-4"
    code = Column(String(20), unique=True, nullable=False)  # e.g., "CBC", "844"
    description = Column(Text, nullable=True)
    country = Column(String(50), default="Kenya")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    subjects = relationship("Subject", back_populates="curriculum")
    grades = relationship("Grade", back_populates="curriculum")


class Subject(Base):
    """Subject within a curriculum (e.g., Mathematics, English)."""
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    curriculum_id = Column(Integer, ForeignKey("curricula.id"), nullable=False)
    name = Column(String(100), nullable=False)
    code = Column(String(20), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    curriculum = relationship("Curriculum", back_populates="subjects")
    strands = relationship("Strand", back_populates="subject")
    questions = relationship("Question", back_populates="subject")


class Grade(Base):
    """Grade/Form level (e.g., Grade 7, Form 1)."""
    __tablename__ = "grades"

    id = Column(Integer, primary_key=True, index=True)
    curriculum_id = Column(Integer, ForeignKey("curricula.id"), nullable=False)
    name = Column(String(50), nullable=False)  # e.g., "Grade 7", "Form 1"
    level = Column(Integer, nullable=False)  # Numeric level for ordering
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    curriculum = relationship("Curriculum", back_populates="grades")
    strands = relationship("Strand", back_populates="grade")
    questions = relationship("Question", back_populates="grade")


class Strand(Base):
    """Major topic area within a subject and grade (e.g., Numbers, Algebra)."""
    __tablename__ = "strands"

    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    grade_id = Column(Integer, ForeignKey("grades.id"), nullable=False)
    name = Column(String(100), nullable=False)
    code = Column(String(20), nullable=False)
    description = Column(Text, nullable=True)
    order = Column(Integer, default=0)  # Display order
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    subject = relationship("Subject", back_populates="strands")
    grade = relationship("Grade", back_populates="strands")
    substrands = relationship("Substrand", back_populates="strand")


class Substrand(Base):
    """Sub-topic within a strand (e.g., Fractions, Linear Equations)."""
    __tablename__ = "substrands"

    id = Column(Integer, primary_key=True, index=True)
    strand_id = Column(Integer, ForeignKey("strands.id"), nullable=False)
    name = Column(String(100), nullable=False)
    code = Column(String(20), nullable=False)
    description = Column(Text, nullable=True)
    order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    strand = relationship("Strand", back_populates="substrands")
    concepts = relationship("Concept", back_populates="substrand")


class Concept(Base):
    """Atomic learning concept/skill (e.g., Adding fractions with like denominators)."""
    __tablename__ = "concepts"

    id = Column(Integer, primary_key=True, index=True)
    substrand_id = Column(Integer, ForeignKey("substrands.id"), nullable=False)
    name = Column(String(200), nullable=False)
    code = Column(String(30), nullable=False)
    description = Column(Text, nullable=True)
    order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    substrand = relationship("Substrand", back_populates="concepts")
    lessons = relationship("Lesson", back_populates="concept")
    question_concepts = relationship("QuestionConcept", back_populates="concept")
    masteries = relationship("Mastery", back_populates="concept")

    # Prerequisite relationships
    prerequisites = relationship(
        "ConceptPrerequisite",
        foreign_keys="ConceptPrerequisite.concept_id",
        back_populates="concept",
    )
    dependent_concepts = relationship(
        "ConceptPrerequisite",
        foreign_keys="ConceptPrerequisite.prereq_concept_id",
        back_populates="prereq_concept",
    )


class ConceptPrerequisite(Base):
    """Prerequisite relationship between concepts (directed edge in knowledge graph)."""
    __tablename__ = "concept_prerequisites"

    id = Column(Integer, primary_key=True, index=True)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False)
    prereq_concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    concept = relationship(
        "Concept",
        foreign_keys=[concept_id],
        back_populates="prerequisites",
    )
    prereq_concept = relationship(
        "Concept",
        foreign_keys=[prereq_concept_id],
        back_populates="dependent_concepts",
    )
