"""
Content models: Lesson, Question, QuestionConcept.
"""

from django.conf import settings
from django.db import models


class Lesson(models.Model):
    """Micro-lesson content for a concept."""

    concept = models.ForeignKey(
        "curriculum.Concept",
        on_delete=models.CASCADE,
        related_name="lessons",
    )
    title = models.CharField(max_length=200)
    content_markdown = models.TextField()
    summary = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    estimated_minutes = models.IntegerField(default=10)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_lessons",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "lessons"
        ordering = ["order"]

    def __str__(self):
        return self.title


class Question(models.Model):
    """Question for diagnostics and practice."""

    class QuestionType(models.TextChoices):
        MCQ = "mcq", "Multiple Choice"
        TRUE_FALSE = "true_false", "True/False"
        SHORT_ANSWER = "short_answer", "Short Answer"
        FILL_BLANK = "fill_blank", "Fill in the Blank"

    subject = models.ForeignKey(
        "curriculum.Subject",
        on_delete=models.CASCADE,
        related_name="questions",
    )
    question_type = models.CharField(
        max_length=20,
        choices=QuestionType.choices,
        default=QuestionType.MCQ,
    )
    text = models.TextField()
    options = models.JSONField(default=list)  # For MCQ: ["A", "B", "C", "D"]
    correct_answer = models.CharField(max_length=500)
    explanation = models.TextField(blank=True)
    hint = models.TextField(blank=True)
    difficulty = models.IntegerField(default=5)  # 1-10 scale
    is_diagnostic = models.BooleanField(default=False)  # Can be used in diagnostics
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_questions",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "questions"

    def __str__(self):
        return self.text[:50]


class QuestionConcept(models.Model):
    """Link between questions and concepts (many-to-many)."""

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="question_concepts",
    )
    concept = models.ForeignKey(
        "curriculum.Concept",
        on_delete=models.CASCADE,
        related_name="question_concepts",
    )
    is_primary = models.BooleanField(default=True)  # Primary vs secondary concept
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "question_concepts"
        unique_together = ("question", "concept")

    def __str__(self):
        return f"{self.question.id} -> {self.concept.name}"
