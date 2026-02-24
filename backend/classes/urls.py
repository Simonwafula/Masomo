"""
Classes URL configuration.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"", views.ClassViewSet, basename="class")

urlpatterns = [
    path("join/", views.JoinClassView.as_view(), name="join-class"),
    path("<int:class_id>/leave/", views.LeaveClassView.as_view(), name="leave-class"),
    path("<int:class_id>/students/<int:student_id>/remove/", views.RemoveStudentView.as_view(), name="remove-student"),
    path("", include(router.urls)),
]
