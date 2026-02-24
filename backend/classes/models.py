"""
Classes models: Class, ClassStudent.
"""

import secrets
import string

from django.conf import settings
from django.db import models


def generate_join_code():
    """Generate a random 6-character join code."""
    chars = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(chars) for _ in range(6))


class Class(models.Model):
    """A class/section managed by a teacher."""

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="taught_classes",
    )
    grade = models.ForeignKey(
        "curriculum.Grade",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="classes",
    )
    subject = models.ForeignKey(
        "curriculum.Subject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="classes",
    )
    join_code = models.CharField(
        max_length=10,
        unique=True,
        default=generate_join_code,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "classes"
        verbose_name_plural = "Classes"

    def __str__(self):
        return f"{self.name} ({self.teacher.email})"

    def regenerate_join_code(self):
        """Generate a new join code."""
        self.join_code = generate_join_code()
        self.save(update_fields=["join_code"])


class ClassStudent(models.Model):
    """Link between classes and students."""

    classroom = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name="students",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrolled_classes",
    )
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "class_students"
        unique_together = ("classroom", "student")

    def __str__(self):
        return f"{self.student.email} in {self.classroom.name}"
