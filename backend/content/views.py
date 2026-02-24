"""
Content views.
"""

from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Lesson, Question, QuestionConcept
from .serializers import LessonSerializer, QuestionSerializer


class IsAdminOrReadOnly(permissions.BasePermission):
    """Allow read-only for authenticated users, write for admins."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.role == "admin"


class LessonViewSet(viewsets.ModelViewSet):
    """ViewSet for lessons."""

    queryset = Lesson.objects.filter(is_active=True)
    serializer_class = LessonSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        concept_id = self.request.query_params.get("concept")
        if concept_id:
            queryset = queryset.filter(concept_id=concept_id)
        return queryset

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class QuestionViewSet(viewsets.ModelViewSet):
    """ViewSet for questions."""

    queryset = Question.objects.filter(is_active=True)
    serializer_class = QuestionSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        subject_id = self.request.query_params.get("subject")
        concept_id = self.request.query_params.get("concept")
        difficulty = self.request.query_params.get("difficulty")
        is_diagnostic = self.request.query_params.get("is_diagnostic")

        if subject_id:
            queryset = queryset.filter(subject_id=subject_id)
        if concept_id:
            queryset = queryset.filter(question_concepts__concept_id=concept_id)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        if is_diagnostic is not None:
            queryset = queryset.filter(is_diagnostic=is_diagnostic.lower() == "true")

        return queryset.distinct()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=["post"])
    def bulk_import(self, request):
        """Bulk import questions from JSON."""
        if request.user.role != "admin":
            return Response(
                {"error": "Only admins can bulk import"},
                status=status.HTTP_403_FORBIDDEN,
            )

        questions_data = request.data.get("questions", [])
        created = []
        errors = []

        for i, q_data in enumerate(questions_data):
            serializer = QuestionSerializer(data=q_data)
            if serializer.is_valid():
                serializer.save(created_by=request.user)
                created.append(serializer.data["id"])
            else:
                errors.append({"index": i, "errors": serializer.errors})

        return Response({
            "created_count": len(created),
            "created_ids": created,
            "errors": errors,
        })
