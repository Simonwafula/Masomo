"""
URL configuration for Masomo project.
"""

from django.contrib import admin
from django.urls import include, path
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Health check endpoint."""

    permission_classes = []

    def get(self, request):
        return Response({"status": "healthy", "service": "masomo-api"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", HealthCheckView.as_view(), name="health"),
    path("api/v1/auth/", include("users.urls")),
    path("api/v1/curriculum/", include("curriculum.urls")),
    path("api/v1/content/", include("content.urls")),
    path("api/v1/learning/", include("learning.urls")),
    path("api/v1/classes/", include("classes.urls")),
]
