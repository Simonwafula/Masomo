"""
Curriculum URL configuration.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"curricula", views.CurriculumViewSet, basename="curriculum")
router.register(r"subjects", views.SubjectViewSet, basename="subject")
router.register(r"grades", views.GradeViewSet, basename="grade")
router.register(r"strands", views.StrandViewSet, basename="strand")
router.register(r"substrands", views.SubstrandViewSet, basename="substrand")
router.register(r"concepts", views.ConceptViewSet, basename="concept")
router.register(r"prerequisites", views.ConceptPrerequisiteViewSet, basename="prerequisite")

urlpatterns = [
    path("", include(router.urls)),
]
