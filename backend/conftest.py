"""
Pytest configuration and fixtures for Masomo tests.
"""

import pytest
from django.contrib.auth import get_user_model

from content.models import Question, QuestionConcept
from curriculum.models import (
    Concept,
    ConceptPrerequisite,
    Curriculum,
    Grade,
    Strand,
    Subject,
    Substrand,
)

User = get_user_model()


@pytest.fixture
def db(db):
    """Provide database access."""
    return db


@pytest.fixture
def sample_student(db):
    """Create a sample student user."""
    user = User.objects.create_user(
        email="test.student@masomo.co.ke",
        password="testpass123",
        first_name="Test",
        last_name="Student",
        role="student",
    )
    return user


@pytest.fixture
def sample_teacher(db):
    """Create a sample teacher user."""
    user = User.objects.create_user(
        email="test.teacher@masomo.co.ke",
        password="testpass123",
        first_name="Test",
        last_name="Teacher",
        role="teacher",
    )
    return user


@pytest.fixture
def sample_curriculum(db):
    """Create a sample curriculum."""
    curriculum = Curriculum.objects.create(
        name="Test Curriculum",
        code="TEST",
        country="Kenya",
    )
    return curriculum


@pytest.fixture
def sample_subject(db, sample_curriculum):
    """Create a sample subject."""
    subject = Subject.objects.create(
        curriculum=sample_curriculum,
        name="Test Mathematics",
        code="TEST-MATH",
    )
    return subject


@pytest.fixture
def sample_grade(db, sample_curriculum):
    """Create a sample grade."""
    grade = Grade.objects.create(
        curriculum=sample_curriculum,
        name="Test Grade 7",
        level=7,
    )
    return grade


@pytest.fixture
def sample_concepts(db, sample_subject, sample_grade):
    """Create sample concepts with prerequisites."""
    # Create strand and substrand
    strand = Strand.objects.create(
        subject=sample_subject,
        grade=sample_grade,
        name="Test Strand",
        code="TEST-S",
        order=1,
    )
    substrand = Substrand.objects.create(
        strand=strand,
        name="Test Substrand",
        code="TEST-SS",
        order=1,
    )

    # Create concepts
    c1 = Concept.objects.create(
        substrand=substrand,
        name="Concept 1",
        code="C1",
        order=1,
    )
    c2 = Concept.objects.create(
        substrand=substrand,
        name="Concept 2",
        code="C2",
        order=2,
    )
    c3 = Concept.objects.create(
        substrand=substrand,
        name="Concept 3",
        code="C3",
        order=3,
    )

    # Create prerequisites: c3 -> c2 -> c1
    ConceptPrerequisite.objects.create(concept=c2, prerequisite=c1)
    ConceptPrerequisite.objects.create(concept=c3, prerequisite=c2)

    return c1, c2, c3


@pytest.fixture
def sample_questions(db, sample_subject, sample_concepts):
    """Create sample questions tagged to concepts."""
    c1, c2, c3 = sample_concepts
    questions = []

    # Easy question for c1
    q1 = Question.objects.create(
        subject=sample_subject,
        question_type="mcq",
        text="Easy question for concept 1?",
        options=["A", "B", "C", "D"],
        correct_answer="A",
        difficulty=2,
        is_diagnostic=True,
    )
    QuestionConcept.objects.create(question=q1, concept=c1, is_primary=True)
    questions.append(q1)

    # Medium question for c2
    q2 = Question.objects.create(
        subject=sample_subject,
        question_type="mcq",
        text="Medium question for concept 2?",
        options=["A", "B", "C", "D"],
        correct_answer="B",
        difficulty=5,
        is_diagnostic=True,
    )
    QuestionConcept.objects.create(question=q2, concept=c2, is_primary=True)
    questions.append(q2)

    # Hard question for c3
    q3 = Question.objects.create(
        subject=sample_subject,
        question_type="mcq",
        text="Hard question for concept 3?",
        options=["A", "B", "C", "D"],
        correct_answer="C",
        difficulty=10,
        is_diagnostic=True,
    )
    QuestionConcept.objects.create(question=q3, concept=c3, is_primary=True)
    questions.append(q3)

    return questions
