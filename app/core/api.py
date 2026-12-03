from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.throttling import AnonRateThrottle

from .models import Facility, Service
from .serializers import AppointmentSerializer, FacilitySerializer, ServiceSerializer
from .views import with_catalog


class AppointmentSubmitThrottle(AnonRateThrottle):
    scope = "appointment_submit"


class FacilityViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = FacilitySerializer

    def get_queryset(self):
        return with_catalog(Facility.objects.all())


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = ServiceSerializer

    def get_queryset(self):
        return Service.objects.filter(is_active=True).select_related("department__facility")


class AppointmentCreateView(generics.CreateAPIView):
    """Public, write-only. There is deliberately no list or retrieve."""

    permission_classes = [AllowAny]
    serializer_class = AppointmentSerializer
    throttle_classes = [AppointmentSubmitThrottle]