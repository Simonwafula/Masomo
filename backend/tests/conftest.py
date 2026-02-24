"""
Pytest configuration and fixtures.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.core.security import get_password_hash
from app.models.user import User, UserRole, StudentProfile
from app.models.curriculum import (
    Curriculum,
    Subject,
    Grade,
    Strand,
    Substrand,
    Concept,
    ConceptPrerequisite,
)
from app.models.content import Question, QuestionConcept, QuestionType


# Use SQLite for testing
TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_curriculum(db):
    """Create sample curriculum."""
    curriculum = Curriculum(name="Test Curriculum", code="TEST", country="Kenya")
    db.add(curriculum)
    db.commit()
    return curriculum


@pytest.fixture
def sample_subject(db, sample_curriculum):
    """Create sample subject."""
    subject = Subject(
        curriculum_id=sample_curriculum.id,
        name="Mathematics",
        code="MATH",
    )
    db.add(subject)
    db.commit()
    return subject


@pytest.fixture
def sample_grade(db, sample_curriculum):
    """Create sample grade."""
    grade = Grade(
        curriculum_id=sample_curriculum.id,
        name="Grade 7",
        level=7,
    )
    db.add(grade)
    db.commit()
    return grade


@pytest.fixture
def sample_concepts(db, sample_subject, sample_grade):
    """Create sample concepts with prerequisites."""
    # Create strand
    strand = Strand(
        subject_id=sample_subject.id,
        grade_id=sample_grade.id,
        name="Numbers",
        code="NUM",
    )
    db.add(strand)
    db.flush()

    # Create substrand
    substrand = Substrand(
        strand_id=strand.id,
        name="Whole Numbers",
        code="NUM-WN",
    )
    db.add(substrand)
    db.flush()

    # Create concepts
    c1 = Concept(substrand_id=substrand.id, name="Place Value", code="C1", order=1)
    c2 = Concept(substrand_id=substrand.id, name="Addition", code="C2", order=2)
    c3 = Concept(substrand_id=substrand.id, name="Multiplication", code="C3", order=3)
    db.add_all([c1, c2, c3])
    db.flush()

    # Create prerequisites: c2 depends on c1, c3 depends on c2
    prereq1 = ConceptPrerequisite(concept_id=c2.id, prereq_concept_id=c1.id)
    prereq2 = ConceptPrerequisite(concept_id=c3.id, prereq_concept_id=c2.id)
    db.add_all([prereq1, prereq2])

    db.commit()
    return [c1, c2, c3]


@pytest.fixture
def sample_student(db, sample_curriculum, sample_grade):
    """Create sample student."""
    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("password"),
        full_name="Test Student",
        role=UserRole.STUDENT,
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        curriculum_id=sample_curriculum.id,
        grade_id=sample_grade.id,
        onboarding_completed=True,
    )
    db.add(profile)
    db.commit()

    return profile


@pytest.fixture
def sample_questions(db, sample_subject, sample_grade, sample_concepts):
    """Create sample questions."""
    questions = []
    c1, c2, c3 = sample_concepts

    for i, concept in enumerate([c1, c2, c3]):
        for diff in range(1, 6):  # 5 questions per concept
            q = Question(
                subject_id=sample_subject.id,
                grade_id=sample_grade.id,
                question_type=QuestionType.MULTIPLE_CHOICE,
                difficulty=diff * 2,
                stem=f"Question for {concept.name} difficulty {diff}",
                options=["A", "B", "C", "D"],
                correct_answer="A",
            )
            db.add(q)
            db.flush()

            qc = QuestionConcept(
                question_id=q.id,
                concept_id=concept.id,
                is_primary=1,
            )
            db.add(qc)
            questions.append(q)

    db.commit()
    return questions
