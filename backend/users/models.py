"""
Custom User model and related models.
"""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """Custom user manager."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom user model with role-based access."""

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        TEACHER = "teacher", "Teacher"
        PARENT = "parent", "Parent"
        ADMIN = "admin", "Admin"

    username = None  # Remove username field
    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT,
    )
    phone = models.CharField(max_length=20, blank=True)
    avatar_url = models.URLField(blank=True)

    # For students
    grade = models.ForeignKey(
        "curriculum.Grade",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
    )
    curriculum = models.ForeignKey(
        "curriculum.Curriculum",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
    )
    onboarding_complete = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class StudentParent(models.Model):
    """Link between students and parents."""

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="parents",
        limit_choices_to={"role": User.Role.STUDENT},
    )
    parent = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="children",
        limit_choices_to={"role": User.Role.PARENT},
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "student_parents"
        unique_together = ("student", "parent")

    def __str__(self):
        return f"{self.parent.email} -> {self.student.email}"
