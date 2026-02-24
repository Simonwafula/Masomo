"""
Content serializers.
"""

from rest_framework import serializers

from .models import Lesson, Question, QuestionConcept


class LessonSerializer(serializers.ModelSerializer):
    """Serializer for lessons."""

    concept_name = serializers.CharField(source="concept.name", read_only=True)
    created_by_email = serializers.EmailField(source="created_by.email", read_only=True)

    class Meta:
        model = Lesson
        fields = [
            "id",
            "concept",
            "concept_name",
            "title",
            "content_markdown",
            "summary",
            "order",
            "estimated_minutes",
            "is_active",
            "created_by",
            "created_by_email",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "created_at", "updated_at"]


class QuestionConceptSerializer(serializers.ModelSerializer):
    """Serializer for question-concept relationships."""

    concept_name = serializers.CharField(source="concept.name", read_only=True)

    class Meta:
        model = QuestionConcept
        fields = ["id", "concept", "concept_name", "is_primary", "created_at"]
        read_only_fields = ["id", "created_at"]


class QuestionSerializer(serializers.ModelSerializer):
    """Serializer for questions."""

    subject_name = serializers.CharField(source="subject.name", read_only=True)
    created_by_email = serializers.EmailField(source="created_by.email", read_only=True)
    question_concepts = QuestionConceptSerializer(many=True, read_only=True)
    concept_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
    )

    class Meta:
        model = Question
        fields = [
            "id",
            "subject",
            "subject_name",
            "question_type",
            "text",
            "options",
            "correct_answer",
            "explanation",
            "hint",
            "difficulty",
            "is_diagnostic",
            "is_active",
            "created_by",
            "created_by_email",
            "question_concepts",
            "concept_ids",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "created_at", "updated_at"]

    def create(self, validated_data):
        concept_ids = validated_data.pop("concept_ids", [])
        question = Question.objects.create(**validated_data)

        # Create question-concept relationships
        for i, concept_id in enumerate(concept_ids):
            QuestionConcept.objects.create(
                question=question,
                concept_id=concept_id,
                is_primary=(i == 0),  # First concept is primary
            )

        return question

    def update(self, instance, validated_data):
        concept_ids = validated_data.pop("concept_ids", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update concept relationships if provided
        if concept_ids is not None:
            instance.question_concepts.all().delete()
            for i, concept_id in enumerate(concept_ids):
                QuestionConcept.objects.create(
                    question=instance,
                    concept_id=concept_id,
                    is_primary=(i == 0),
                )

        return instance


class QuestionForStudentSerializer(serializers.ModelSerializer):
    """Serializer for questions shown to students (no correct answer)."""

    class Meta:
        model = Question
        fields = [
            "id",
            "question_type",
            "text",
            "options",
            "hint",
            "difficulty",
        ]
