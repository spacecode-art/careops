from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import api

router = DefaultRouter()
router.register("facilities", api.FacilityViewSet, basename="facility")
router.register("services", api.ServiceViewSet, basename="service")

urlpatterns = [
    path("appointments/", api.AppointmentCreateView.as_view(), name="appointment-create"),
    path("", include(router.urls)),
]