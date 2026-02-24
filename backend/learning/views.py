"""
Learning views.
"""

from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from content.models import Question
from curriculum.models import Subject

from .models import DiagnosticSession, LearningPath, Mastery, StudentResponse
from .serializers import (
    DiagnosticQuestionSerializer,
    DiagnosticSessionSerializer,
    LearningPathSerializer,
    MasterySerializer,
    StudentResponseSerializer,
    SubmitAnswerSerializer,
)
from .services import LearningEngine


class IsStudent(permissions.BasePermission):
    """Only allow students."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "student"


class DiagnosticSessionViewSet(viewsets.ModelViewSet):
    """ViewSet for diagnostic sessions."""

    serializer_class = DiagnosticSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == "student":
            return DiagnosticSession.objects.filter(student=user)
        elif user.role == "teacher":
            # Teachers can view their students' sessions
            from classes.models import ClassStudent
            student_ids = ClassStudent.objects.filter(
                classroom__teacher=user,
                is_active=True,
            ).values_list("student_id", flat=True)
            return DiagnosticSession.objects.filter(student_id__in=student_ids)
        elif user.role == "admin":
            return DiagnosticSession.objects.all()
        return DiagnosticSession.objects.none()


class StartDiagnosticView(APIView):
    """Start a new diagnostic session."""

    permission_classes = [IsStudent]

    def post(self, request):
        subject_id = request.data.get("subject_id")
        if not subject_id:
            return Response(
                {"error": "subject_id is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            subject = Subject.objects.get(id=subject_id, is_active=True)
        except Subject.DoesNotExist:
            return Response(
                {"error": "Subject not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check for existing in-progress session
        existing = DiagnosticSession.objects.filter(
            student=request.user,
            subject=subject,
            status=DiagnosticSession.Status.IN_PROGRESS,
        ).first()

        if existing:
            return Response(
                {"error": "You have an in-progress diagnostic for this subject", "session_id": existing.id},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Create new session
        session = DiagnosticSession.objects.create(
            student=request.user,
            subject=subject,
        )

        return Response(DiagnosticSessionSerializer(session).data, status=status.HTTP_201_CREATED)


class GetNextQuestionView(APIView):
    """Get the next question for a diagnostic session."""

    permission_classes = [IsStudent]

    def get(self, request, session_id):
        try:
            session = DiagnosticSession.objects.get(
                id=session_id,
                student=request.user,
                status=DiagnosticSession.Status.IN_PROGRESS,
            )
        except DiagnosticSession.DoesNotExist:
            return Response(
                {"error": "Session not found or not in progress"},
                status=status.HTTP_404_NOT_FOUND,
            )

        engine = LearningEngine()
        question = engine.get_next_diagnostic_question(session)

        if question is None:
            # No more questions, complete the session
            session.status = DiagnosticSession.Status.COMPLETED
            session.completed_at = timezone.now()
            session.save()
            return Response({
                "completed": True,
                "session": DiagnosticSessionSerializer(session).data,
            })

        from content.serializers import QuestionForStudentSerializer
        return Response({
            "completed": False,
            "question": QuestionForStudentSerializer(question).data,
            "question_number": session.questions_count + 1,
            "total_questions": 15,  # Target questions
            "session_id": session.id,
        })


class SubmitAnswerView(APIView):
    """Submit an answer for a diagnostic question."""

    permission_classes = [IsStudent]

    def post(self, request, session_id):
        try:
            session = DiagnosticSession.objects.get(
                id=session_id,
                student=request.user,
                status=DiagnosticSession.Status.IN_PROGRESS,
            )
        except DiagnosticSession.DoesNotExist:
            return Response(
                {"error": "Session not found or not in progress"},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = SubmitAnswerSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        try:
            question = Question.objects.get(id=data["question_id"])
        except Question.DoesNotExist:
            return Response(
                {"error": "Question not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check answer
        is_correct = not data["is_skip"] and data["given_answer"].strip().lower() == question.correct_answer.strip().lower()

        # Create response
        response = StudentResponse.objects.create(
            student=request.user,
            question=question,
            session=session,
            given_answer=data["given_answer"],
            is_correct=is_correct,
            is_skip=data["is_skip"],
            time_spent_seconds=data["time_spent_seconds"],
        )

        # Update session stats
        session.questions_count += 1
        if is_correct:
            session.correct_count += 1

        # Update mastery
        engine = LearningEngine()
        engine.update_mastery(request.user.id, question, is_correct, data["is_skip"])

        # Adjust difficulty
        session.current_difficulty = engine.adjust_difficulty(
            session.current_difficulty, is_correct
        )
        session.save()

        return Response({
            "is_correct": is_correct,
            "correct_answer": question.correct_answer,
            "explanation": question.explanation,
            "questions_count": session.questions_count,
            "correct_count": session.correct_count,
        })


class CompleteDiagnosticView(APIView):
    """Manually complete a diagnostic session."""

    permission_classes = [IsStudent]

    def post(self, request, session_id):
        try:
            session = DiagnosticSession.objects.get(
                id=session_id,
                student=request.user,
                status=DiagnosticSession.Status.IN_PROGRESS,
            )
        except DiagnosticSession.DoesNotExist:
            return Response(
                {"error": "Session not found or not in progress"},
                status=status.HTTP_404_NOT_FOUND,
            )

        session.status = DiagnosticSession.Status.COMPLETED
        session.completed_at = timezone.now()
        session.save()

        # Generate learning path
        engine = LearningEngine()
        path_data = engine.generate_learning_path(request.user.id, session.subject_id)

        return Response({
            "session": DiagnosticSessionSerializer(session).data,
            "learning_path": path_data,
        })


class WeaknessMapView(APIView):
    """Get weakness map for a student in a subject."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, subject_id):
        student_id = request.query_params.get("student_id", request.user.id)

        # Teachers can view their students' weakness maps
        if str(student_id) != str(request.user.id):
            if request.user.role not in ["teacher", "admin"]:
                return Response(
                    {"error": "Not authorized to view other students' data"},
                    status=status.HTTP_403_FORBIDDEN,
                )

        engine = LearningEngine()
        weakness_map = engine.generate_weakness_map(student_id, subject_id)
        return Response(weakness_map)


class LearningPathView(APIView):
    """Get or generate learning path."""

    permission_classes = [IsStudent]

    def get(self, request, subject_id):
        engine = LearningEngine()
        path_data = engine.generate_learning_path(request.user.id, subject_id)
        return Response(path_data)


class MasteryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing mastery levels."""

    serializer_class = MasterySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        student_id = self.request.query_params.get("student_id")

        if student_id and user.role in ["teacher", "admin"]:
            return Mastery.objects.filter(student_id=student_id)
        return Mastery.objects.filter(student=user)


class PracticeQuestionView(APIView):
    """Get practice questions for a concept."""

    permission_classes = [IsStudent]

    def get(self, request, concept_id):
        count = int(request.query_params.get("count", 5))
        engine = LearningEngine()
        questions = engine.get_practice_questions(request.user.id, concept_id, count)

        from content.serializers import QuestionForStudentSerializer
        return Response({
            "questions": QuestionForStudentSerializer(questions, many=True).data,
            "count": len(questions),
        })


class SubmitPracticeAnswerView(APIView):
    """Submit an answer for practice."""

    permission_classes = [IsStudent]

    def post(self, request):
        serializer = SubmitAnswerSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        try:
            question = Question.objects.get(id=data["question_id"])
        except Question.DoesNotExist:
            return Response(
                {"error": "Question not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        is_correct = not data["is_skip"] and data["given_answer"].strip().lower() == question.correct_answer.strip().lower()

        # Create response
        StudentResponse.objects.create(
            student=request.user,
            question=question,
            given_answer=data["given_answer"],
            is_correct=is_correct,
            is_skip=data["is_skip"],
            time_spent_seconds=data["time_spent_seconds"],
        )

        # Update mastery
        engine = LearningEngine()
        masteries = engine.update_mastery(request.user.id, question, is_correct, data["is_skip"])

        return Response({
            "is_correct": is_correct,
            "correct_answer": question.correct_answer,
            "explanation": question.explanation,
            "masteries": MasterySerializer(masteries, many=True).data,
        })
