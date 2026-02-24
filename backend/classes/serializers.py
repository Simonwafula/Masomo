"""
Classes serializers.
"""

from rest_framework import serializers

from users.serializers import UserSerializer

from .models import Class, ClassStudent


class ClassSerializer(serializers.ModelSerializer):
    """Serializer for classes."""

    teacher_name = serializers.CharField(source="teacher.full_name", read_only=True)
    teacher_email = serializers.EmailField(source="teacher.email", read_only=True)
    grade_name = serializers.CharField(source="grade.name", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = Class
        fields = [
            "id",
            "name",
            "description",
            "teacher",
            "teacher_name",
            "teacher_email",
            "grade",
            "grade_name",
            "subject",
            "subject_name",
            "join_code",
            "student_count",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "teacher", "join_code", "created_at", "updated_at"]

    def get_student_count(self, obj):
        return obj.students.filter(is_active=True).count()


class ClassStudentSerializer(serializers.ModelSerializer):
    """Serializer for class-student relationships."""

    student_info = UserSerializer(source="student", read_only=True)
    class_name = serializers.CharField(source="classroom.name", read_only=True)

    class Meta:
        model = ClassStudent
        fields = [
            "id",
            "classroom",
            "class_name",
            "student",
            "student_info",
            "joined_at",
            "is_active",
        ]
        read_only_fields = ["id", "joined_at"]


class JoinClassSerializer(serializers.Serializer):
    """Serializer for joining a class with a code."""

    join_code = serializers.CharField(max_length=10)

    def validate_join_code(self, value):
        try:
            classroom = Class.objects.get(join_code=value.upper(), is_active=True)
        except Class.DoesNotExist:
            raise serializers.ValidationError("Invalid or expired join code.")
        return classroom


class ClassDetailSerializer(ClassSerializer):
    """Detailed serializer for class with student list."""

    students = ClassStudentSerializer(many=True, read_only=True)

    class Meta(ClassSerializer.Meta):
        fields = ClassSerializer.Meta.fields + ["students"]
