"""
Classes views.
"""

from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from learning.models import Mastery
from learning.serializers import MasterySerializer

from .models import Class, ClassStudent
from .serializers import (
    ClassDetailSerializer,
    ClassSerializer,
    ClassStudentSerializer,
    JoinClassSerializer,
)


class IsTeacher(permissions.BasePermission):
    """Only allow teachers."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "teacher"


class IsTeacherOrStudent(permissions.BasePermission):
    """Allow teachers and students."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ["teacher", "student"]


class ClassViewSet(viewsets.ModelViewSet):
    """ViewSet for classes."""

    permission_classes = [IsTeacherOrStudent]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ClassDetailSerializer
        return ClassSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == "teacher":
            return Class.objects.filter(teacher=user, is_active=True)
        elif user.role == "student":
            return Class.objects.filter(
                students__student=user,
                students__is_active=True,
                is_active=True,
            )
        elif user.role == "admin":
            return Class.objects.filter(is_active=True)
        return Class.objects.none()

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)

    @action(detail=True, methods=["post"])
    def regenerate_code(self, request, pk=None):
        """Regenerate the join code for a class."""
        classroom = self.get_object()
        if classroom.teacher != request.user:
            return Response(
                {"error": "Only the teacher can regenerate the code"},
                status=status.HTTP_403_FORBIDDEN,
            )
        classroom.regenerate_join_code()
        return Response({"join_code": classroom.join_code})

    @action(detail=True, methods=["get"])
    def weakness_heatmap(self, request, pk=None):
        """Get weakness heatmap for all students in a class."""
        classroom = self.get_object()
        if classroom.teacher != request.user and request.user.role != "admin":
            return Response(
                {"error": "Not authorized"},
                status=status.HTTP_403_FORBIDDEN,
            )

        student_ids = classroom.students.filter(is_active=True).values_list("student_id", flat=True)

        # Get all masteries for class students
        masteries = Mastery.objects.filter(
            student_id__in=student_ids,
        ).select_related("concept", "student")

        # Organize by concept
        heatmap = {}
        for mastery in masteries:
            concept_id = mastery.concept_id
            if concept_id not in heatmap:
                heatmap[concept_id] = {
                    "concept_id": concept_id,
                    "concept_name": mastery.concept.name,
                    "students": [],
                    "avg_mastery": 0,
                }
            heatmap[concept_id]["students"].append({
                "student_id": mastery.student_id,
                "student_name": mastery.student.full_name,
                "mastery_score": mastery.mastery_score,
            })

        # Calculate averages
        for concept_id, data in heatmap.items():
            scores = [s["mastery_score"] for s in data["students"]]
            data["avg_mastery"] = sum(scores) / len(scores) if scores else 0

        return Response({
            "class_id": classroom.id,
            "class_name": classroom.name,
            "student_count": len(student_ids),
            "concepts": list(heatmap.values()),
        })


class JoinClassView(APIView):
    """Join a class using a code."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if request.user.role != "student":
            return Response(
                {"error": "Only students can join classes"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = JoinClassSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        classroom = serializer.validated_data["join_code"]

        # Check if already enrolled
        existing = ClassStudent.objects.filter(
            classroom=classroom,
            student=request.user,
        ).first()

        if existing:
            if existing.is_active:
                return Response(
                    {"error": "You are already enrolled in this class"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            # Reactivate enrollment
            existing.is_active = True
            existing.save()
            return Response(ClassSerializer(classroom).data)

        # Create enrollment
        ClassStudent.objects.create(
            classroom=classroom,
            student=request.user,
        )

        return Response(ClassSerializer(classroom).data, status=status.HTTP_201_CREATED)


class LeaveClassView(APIView):
    """Leave a class."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, class_id):
        if request.user.role != "student":
            return Response(
                {"error": "Only students can leave classes"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            enrollment = ClassStudent.objects.get(
                classroom_id=class_id,
                student=request.user,
                is_active=True,
            )
        except ClassStudent.DoesNotExist:
            return Response(
                {"error": "You are not enrolled in this class"},
                status=status.HTTP_404_NOT_FOUND,
            )

        enrollment.is_active = False
        enrollment.save()

        return Response({"message": "Successfully left the class"})


class RemoveStudentView(APIView):
    """Remove a student from a class (teacher only)."""

    permission_classes = [IsTeacher]

    def post(self, request, class_id, student_id):
        try:
            classroom = Class.objects.get(id=class_id, teacher=request.user)
        except Class.DoesNotExist:
            return Response(
                {"error": "Class not found or not authorized"},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            enrollment = ClassStudent.objects.get(
                classroom=classroom,
                student_id=student_id,
                is_active=True,
            )
        except ClassStudent.DoesNotExist:
            return Response(
                {"error": "Student not found in this class"},
                status=status.HTTP_404_NOT_FOUND,
            )

        enrollment.is_active = False
        enrollment.save()

        return Response({"message": "Student removed from class"})
