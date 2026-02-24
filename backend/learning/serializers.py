"""
Learning serializers.
"""

from rest_framework import serializers

from content.serializers import QuestionForStudentSerializer

from .models import DiagnosticSession, LearningPath, Mastery, StudentResponse


class DiagnosticSessionSerializer(serializers.ModelSerializer):
    """Serializer for diagnostic sessions."""

    subject_name = serializers.CharField(source="subject.name", read_only=True)
    accuracy = serializers.SerializerMethodField()

    class Meta:
        model = DiagnosticSession
        fields = [
            "id",
            "student",
            "subject",
            "subject_name",
            "status",
            "current_difficulty",
            "questions_count",
            "correct_count",
            "accuracy",
            "started_at",
            "completed_at",
        ]
        read_only_fields = [
            "id",
            "student",
            "current_difficulty",
            "questions_count",
            "correct_count",
            "started_at",
            "completed_at",
        ]

    def get_accuracy(self, obj):
        if obj.questions_count == 0:
            return 0
        return round((obj.correct_count / obj.questions_count) * 100, 1)


class StudentResponseSerializer(serializers.ModelSerializer):
    """Serializer for student responses."""

    question_text = serializers.CharField(source="question.text", read_only=True)

    class Meta:
        model = StudentResponse
        fields = [
            "id",
            "student",
            "question",
            "question_text",
            "session",
            "given_answer",
            "is_correct",
            "is_skip",
            "time_spent_seconds",
            "created_at",
        ]
        read_only_fields = ["id", "student", "is_correct", "created_at"]


class SubmitAnswerSerializer(serializers.Serializer):
    """Serializer for submitting an answer."""

    question_id = serializers.IntegerField()
    given_answer = serializers.CharField(allow_blank=True)
    is_skip = serializers.BooleanField(default=False)
    time_spent_seconds = serializers.IntegerField(default=0)


class MasterySerializer(serializers.ModelSerializer):
    """Serializer for mastery levels."""

    concept_name = serializers.CharField(source="concept.name", read_only=True)
    concept_code = serializers.CharField(source="concept.code", read_only=True)

    class Meta:
        model = Mastery
        fields = [
            "id",
            "student",
            "concept",
            "concept_name",
            "concept_code",
            "mastery_score",
            "attempts_count",
            "correct_streak",
            "last_practiced_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "student", "created_at", "updated_at"]


class LearningPathSerializer(serializers.ModelSerializer):
    """Serializer for learning paths."""

    subject_name = serializers.CharField(source="subject.name", read_only=True)
    total_concepts = serializers.SerializerMethodField()
    progress_percent = serializers.SerializerMethodField()

    class Meta:
        model = LearningPath
        fields = [
            "id",
            "student",
            "subject",
            "subject_name",
            "concepts_order",
            "current_index",
            "total_concepts",
            "progress_percent",
            "is_active",
            "generated_at",
            "updated_at",
        ]
        read_only_fields = ["id", "student", "generated_at", "updated_at"]

    def get_total_concepts(self, obj):
        return len(obj.concepts_order)

    def get_progress_percent(self, obj):
        total = len(obj.concepts_order)
        if total == 0:
            return 100
        return round((obj.current_index / total) * 100, 1)


class DiagnosticQuestionSerializer(serializers.Serializer):
    """Serializer for diagnostic question response."""

    question = QuestionForStudentSerializer()
    question_number = serializers.IntegerField()
    total_questions = serializers.IntegerField()
    session_id = serializers.IntegerField()


class WeaknessSerializer(serializers.Serializer):
    """Serializer for weakness map items."""

    concept_id = serializers.IntegerField()
    concept_name = serializers.CharField()
    concept_code = serializers.CharField()
    mastery_score = serializers.FloatField()
    strand_name = serializers.CharField()
    substrand_name = serializers.CharField()
    prerequisite_gaps = serializers.ListField(child=serializers.DictField())


class WeaknessMapSerializer(serializers.Serializer):
    """Serializer for complete weakness map."""

    subject_id = serializers.IntegerField()
    subject_name = serializers.CharField()
    total_concepts = serializers.IntegerField()
    weak_concepts_count = serializers.IntegerField()
    weaknesses = WeaknessSerializer(many=True)
