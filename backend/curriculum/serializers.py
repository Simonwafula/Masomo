"""
Curriculum serializers.
"""

from rest_framework import serializers

from .models import Concept, ConceptPrerequisite, Curriculum, Grade, Strand, Subject, Substrand


class CurriculumSerializer(serializers.ModelSerializer):
    """Serializer for curriculum."""

    class Meta:
        model = Curriculum
        fields = [
            "id",
            "name",
            "code",
            "description",
            "country",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class GradeSerializer(serializers.ModelSerializer):
    """Serializer for grade levels."""

    curriculum_name = serializers.CharField(source="curriculum.name", read_only=True)

    class Meta:
        model = Grade
        fields = [
            "id",
            "curriculum",
            "curriculum_name",
            "name",
            "level",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class SubjectSerializer(serializers.ModelSerializer):
    """Serializer for subjects."""

    curriculum_name = serializers.CharField(source="curriculum.name", read_only=True)

    class Meta:
        model = Subject
        fields = [
            "id",
            "curriculum",
            "curriculum_name",
            "name",
            "code",
            "description",
            "icon",
            "color",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ConceptSerializer(serializers.ModelSerializer):
    """Serializer for concepts."""

    substrand_name = serializers.CharField(source="substrand.name", read_only=True)

    class Meta:
        model = Concept
        fields = [
            "id",
            "substrand",
            "substrand_name",
            "name",
            "code",
            "description",
            "learning_objectives",
            "order",
            "estimated_minutes",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class SubstrandSerializer(serializers.ModelSerializer):
    """Serializer for substrands."""

    strand_name = serializers.CharField(source="strand.name", read_only=True)
    concepts = ConceptSerializer(many=True, read_only=True)

    class Meta:
        model = Substrand
        fields = [
            "id",
            "strand",
            "strand_name",
            "name",
            "code",
            "description",
            "order",
            "is_active",
            "concepts",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class StrandSerializer(serializers.ModelSerializer):
    """Serializer for strands."""

    subject_name = serializers.CharField(source="subject.name", read_only=True)
    grade_name = serializers.CharField(source="grade.name", read_only=True)
    substrands = SubstrandSerializer(many=True, read_only=True)

    class Meta:
        model = Strand
        fields = [
            "id",
            "subject",
            "subject_name",
            "grade",
            "grade_name",
            "name",
            "code",
            "description",
            "order",
            "is_active",
            "substrands",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ConceptPrerequisiteSerializer(serializers.ModelSerializer):
    """Serializer for concept prerequisites."""

    concept_name = serializers.CharField(source="concept.name", read_only=True)
    prerequisite_name = serializers.CharField(source="prerequisite.name", read_only=True)

    class Meta:
        model = ConceptPrerequisite
        fields = [
            "id",
            "concept",
            "concept_name",
            "prerequisite",
            "prerequisite_name",
            "strength",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class CurriculumDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for curriculum with nested subjects and grades."""

    subjects = SubjectSerializer(many=True, read_only=True)
    grades = GradeSerializer(many=True, read_only=True)

    class Meta:
        model = Curriculum
        fields = [
            "id",
            "name",
            "code",
            "description",
            "country",
            "is_active",
            "subjects",
            "grades",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
