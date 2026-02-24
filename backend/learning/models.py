"""
Learning models: DiagnosticSession, StudentResponse, Mastery.
"""

from django.conf import settings
from django.db import models


class DiagnosticSession(models.Model):
    """A diagnostic test session for a student."""

    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        ABANDONED = "abandoned", "Abandoned"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="diagnostic_sessions",
    )
    subject = models.ForeignKey(
        "curriculum.Subject",
        on_delete=models.CASCADE,
        related_name="diagnostic_sessions",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IN_PROGRESS,
    )
    current_difficulty = models.IntegerField(default=5)  # Adaptive difficulty level
    questions_count = models.IntegerField(default=0)
    correct_count = models.IntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "diagnostic_sessions"
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.student.email} - {self.subject.name} ({self.status})"


class StudentResponse(models.Model):
    """A student's response to a question."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="responses",
    )
    question = models.ForeignKey(
        "content.Question",
        on_delete=models.CASCADE,
        related_name="responses",
    )
    session = models.ForeignKey(
        DiagnosticSession,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="responses",
    )
    given_answer = models.CharField(max_length=500, blank=True)
    is_correct = models.BooleanField(default=False)
    is_skip = models.BooleanField(default=False)  # "I don't know" option
    time_spent_seconds = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "student_responses"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.student.email} -> Q{self.question.id}: {'✓' if self.is_correct else '✗'}"


class Mastery(models.Model):
    """Student mastery level for a concept."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="masteries",
    )
    concept = models.ForeignKey(
        "curriculum.Concept",
        on_delete=models.CASCADE,
        related_name="masteries",
    )
    mastery_score = models.FloatField(default=0.5)  # 0.0 to 1.0
    attempts_count = models.IntegerField(default=0)
    correct_streak = models.IntegerField(default=0)
    last_practiced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "masteries"
        verbose_name_plural = "Masteries"
        unique_together = ("student", "concept")

    def __str__(self):
        return f"{self.student.email} - {self.concept.name}: {self.mastery_score:.2f}"


class LearningPath(models.Model):
    """Generated learning path for a student in a subject."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learning_paths",
    )
    subject = models.ForeignKey(
        "curriculum.Subject",
        on_delete=models.CASCADE,
        related_name="learning_paths",
    )
    concepts_order = models.JSONField(default=list)  # Ordered list of concept IDs
    current_index = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "learning_paths"

    def __str__(self):
        return f"{self.student.email} - {self.subject.name} path"
