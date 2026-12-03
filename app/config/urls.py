from django.contrib import admin
from django.urls import include, path

from core import health

urlpatterns = [
    path("health/live/", health.live, name="health_live"),
    path("health/ready/", health.ready, name="health_ready"),
    path("", include("django_prometheus.urls")),  # exposes /metrics
    path("admin/", admin.site.urls),
    path("api/", include("core.api_urls")),
    path("", include("core.urls")),
]