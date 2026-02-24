"""
Learning URL configuration.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"sessions", views.DiagnosticSessionViewSet, basename="diagnostic-session")
router.register(r"mastery", views.MasteryViewSet, basename="mastery")

urlpatterns = [
    path("", include(router.urls)),
    # Diagnostic endpoints
    path("diagnostic/start/", views.StartDiagnosticView.as_view(), name="start-diagnostic"),
    path("diagnostic/<int:session_id>/question/", views.GetNextQuestionView.as_view(), name="get-question"),
    path("diagnostic/<int:session_id>/answer/", views.SubmitAnswerView.as_view(), name="submit-answer"),
    path("diagnostic/<int:session_id>/complete/", views.CompleteDiagnosticView.as_view(), name="complete-diagnostic"),
    # Learning path endpoints
    path("path/<int:subject_id>/", views.LearningPathView.as_view(), name="learning-path"),
    path("weakness-map/<int:subject_id>/", views.WeaknessMapView.as_view(), name="weakness-map"),
    # Practice endpoints
    path("practice/<int:concept_id>/questions/", views.PracticeQuestionView.as_view(), name="practice-questions"),
    path("practice/answer/", views.SubmitPracticeAnswerView.as_view(), name="submit-practice"),
]
