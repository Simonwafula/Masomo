"""
Curriculum views.
"""

from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Concept, ConceptPrerequisite, Curriculum, Grade, Strand, Subject, Substrand
from .serializers import (
    ConceptPrerequisiteSerializer,
    ConceptSerializer,
    CurriculumDetailSerializer,
    CurriculumSerializer,
    GradeSerializer,
    StrandSerializer,
    SubjectSerializer,
    SubstrandSerializer,
)


class IsAdminOrReadOnly(permissions.BasePermission):
    """Allow read-only for authenticated users, write for admins."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.role == "admin"


class CurriculumViewSet(viewsets.ModelViewSet):
    """ViewSet for curricula."""

    queryset = Curriculum.objects.filter(is_active=True)
    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CurriculumDetailSerializer
        return CurriculumSerializer

    @action(detail=True, methods=["get"])
    def subjects(self, request, pk=None):
        """Get subjects for a curriculum."""
        curriculum = self.get_object()
        subjects = curriculum.subjects.filter(is_active=True)
        serializer = SubjectSerializer(subjects, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def grades(self, request, pk=None):
        """Get grades for a curriculum."""
        curriculum = self.get_object()
        grades = curriculum.grades.filter(is_active=True)
        serializer = GradeSerializer(grades, many=True)
        return Response(serializer.data)


class SubjectViewSet(viewsets.ModelViewSet):
    """ViewSet for subjects."""

    queryset = Subject.objects.filter(is_active=True)
    serializer_class = SubjectSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        curriculum_id = self.request.query_params.get("curriculum")
        if curriculum_id:
            queryset = queryset.filter(curriculum_id=curriculum_id)
        return queryset

    @action(detail=True, methods=["get"])
    def strands(self, request, pk=None):
        """Get strands for a subject."""
        subject = self.get_object()
        grade_id = request.query_params.get("grade")
        strands = subject.strands.filter(is_active=True)
        if grade_id:
            strands = strands.filter(grade_id=grade_id)
        serializer = StrandSerializer(strands, many=True)
        return Response(serializer.data)


class GradeViewSet(viewsets.ModelViewSet):
    """ViewSet for grades."""

    queryset = Grade.objects.filter(is_active=True)
    serializer_class = GradeSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        curriculum_id = self.request.query_params.get("curriculum")
        if curriculum_id:
            queryset = queryset.filter(curriculum_id=curriculum_id)
        return queryset


class StrandViewSet(viewsets.ModelViewSet):
    """ViewSet for strands."""

    queryset = Strand.objects.filter(is_active=True)
    serializer_class = StrandSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        subject_id = self.request.query_params.get("subject")
        grade_id = self.request.query_params.get("grade")
        if subject_id:
            queryset = queryset.filter(subject_id=subject_id)
        if grade_id:
            queryset = queryset.filter(grade_id=grade_id)
        return queryset


class SubstrandViewSet(viewsets.ModelViewSet):
    """ViewSet for substrands."""

    queryset = Substrand.objects.filter(is_active=True)
    serializer_class = SubstrandSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        strand_id = self.request.query_params.get("strand")
        if strand_id:
            queryset = queryset.filter(strand_id=strand_id)
        return queryset


class ConceptViewSet(viewsets.ModelViewSet):
    """ViewSet for concepts."""

    queryset = Concept.objects.filter(is_active=True)
    serializer_class = ConceptSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        substrand_id = self.request.query_params.get("substrand")
        if substrand_id:
            queryset = queryset.filter(substrand_id=substrand_id)
        return queryset

    @action(detail=True, methods=["get"])
    def prerequisites(self, request, pk=None):
        """Get prerequisites for a concept."""
        concept = self.get_object()
        prereqs = ConceptPrerequisite.objects.filter(concept=concept)
        serializer = ConceptPrerequisiteSerializer(prereqs, many=True)
        return Response(serializer.data)


class ConceptPrerequisiteViewSet(viewsets.ModelViewSet):
    """ViewSet for concept prerequisites."""

    queryset = ConceptPrerequisite.objects.all()
    serializer_class = ConceptPrerequisiteSerializer
    permission_classes = [IsAdminOrReadOnly]
