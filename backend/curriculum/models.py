"""
Curriculum models: Curriculum, Subject, Grade, Strand, Substrand, Concept.
"""

from django.db import models


class Curriculum(models.Model):
    """National curriculum (e.g., CBC, 8-4-4)."""

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    country = models.CharField(max_length=100, default="Kenya")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "curricula"
        verbose_name_plural = "Curricula"

    def __str__(self):
        return self.name


class Subject(models.Model):
    """Academic subject (e.g., Mathematics, English)."""

    curriculum = models.ForeignKey(
        Curriculum,
        on_delete=models.CASCADE,
        related_name="subjects",
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "subjects"
        unique_together = ("curriculum", "code")

    def __str__(self):
        return f"{self.name} ({self.curriculum.code})"


class Grade(models.Model):
    """Grade level (e.g., Grade 7, Form 2)."""

    curriculum = models.ForeignKey(
        Curriculum,
        on_delete=models.CASCADE,
        related_name="grades",
    )
    name = models.CharField(max_length=50)
    level = models.IntegerField()  # Numeric level for ordering
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "grades"
        unique_together = ("curriculum", "level")
        ordering = ["level"]

    def __str__(self):
        return f"{self.name} ({self.curriculum.code})"


class Strand(models.Model):
    """Major topic area within a subject-grade (e.g., Numbers, Algebra)."""

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="strands",
    )
    grade = models.ForeignKey(
        Grade,
        on_delete=models.CASCADE,
        related_name="strands",
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "strands"
        unique_together = ("subject", "grade", "code")
        ordering = ["order"]

    def __str__(self):
        return f"{self.name} ({self.subject.code} {self.grade.name})"


class Substrand(models.Model):
    """Sub-topic within a strand (e.g., Fractions, Linear Equations)."""

    strand = models.ForeignKey(
        Strand,
        on_delete=models.CASCADE,
        related_name="substrands",
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "substrands"
        unique_together = ("strand", "code")
        ordering = ["order"]

    def __str__(self):
        return f"{self.name} ({self.strand.code})"


class Concept(models.Model):
    """Atomic learning unit (micro-skill)."""

    substrand = models.ForeignKey(
        Substrand,
        on_delete=models.CASCADE,
        related_name="concepts",
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    learning_objectives = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    estimated_minutes = models.IntegerField(default=15)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "concepts"
        unique_together = ("substrand", "code")
        ordering = ["order"]

    def __str__(self):
        return self.name


class ConceptPrerequisite(models.Model):
    """Prerequisite relationship between concepts (directed edge)."""

    concept = models.ForeignKey(
        Concept,
        on_delete=models.CASCADE,
        related_name="prerequisites",
    )
    prerequisite = models.ForeignKey(
        Concept,
        on_delete=models.CASCADE,
        related_name="dependents",
    )
    strength = models.FloatField(default=1.0)  # 0.0-1.0, how critical this prereq is
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "concept_prerequisites"
        unique_together = ("concept", "prerequisite")

    def __str__(self):
        return f"{self.prerequisite.name} -> {self.concept.name}"
