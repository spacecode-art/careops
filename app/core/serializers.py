from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Appointment, Department, Facility, Service


class ServiceBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ["id", "name", "description"]


class DepartmentSerializer(serializers.ModelSerializer):
    services = ServiceBriefSerializer(many=True, read_only=True)

    class Meta:
        model = Department
        fields = ["id", "name", "description", "services"]


class FacilitySerializer(serializers.ModelSerializer):
    departments = DepartmentSerializer(many=True, read_only=True)

    class Meta:
        model = Facility
        fields = ["id", "name", "description", "location", "phone", "email", "departments"]


class ServiceSerializer(serializers.ModelSerializer):
    department = serializers.CharField(source="department.name", read_only=True)
    facility_id = serializers.IntegerField(source="department.facility_id", read_only=True)
    facility_name = serializers.CharField(source="department.facility.name", read_only=True)

    class Meta:
        model = Service
        fields = ["id", "name", "description", "department", "facility_id", "facility_name"]


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = [
            "id", "full_name", "email", "facility", "service",
            "preferred_date", "message", "status", "created_at",
        ]
        read_only_fields = ["id", "status", "created_at"]
        extra_kwargs = {"email": {"write_only": True}}

    def validate(self, attrs):
        # Model.clean() is not run by DRF, so call it here. One rule, three entry points.
        try:
            Appointment(**attrs).clean()
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.message_dict)
        return attrs