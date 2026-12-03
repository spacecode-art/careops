from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from core.models import Appointment, Department, Facility, Service


class ModelFixtureMixin:
    @classmethod
    def setUpTestData(cls):
        cls.facility = Facility.objects.create(name="Demo Clinic", location="Nairobi")
        cls.other_facility = Facility.objects.create(name="Other Clinic", location="Mombasa")
        cls.dept = Department.objects.create(facility=cls.facility, name="Outpatient")
        cls.other_dept = Department.objects.create(facility=cls.other_facility, name="Outpatient")
        cls.service = Service.objects.create(department=cls.dept, name="General consultation")
        cls.other_service = Service.objects.create(department=cls.other_dept, name="Dental care")

    def build_appointment(self, **overrides):
        data = {
            "full_name": "Test Visitor",
            "email": "visitor@example.com",
            "facility": self.facility,
            "service": self.service,
            "preferred_date": timezone.localdate() + timedelta(days=3),
        }
        data.update(overrides)
        return Appointment(**data)


class AppointmentValidationTests(ModelFixtureMixin, TestCase):
    def test_valid_appointment_passes(self):
        self.build_appointment().full_clean()

    def test_default_status_is_pending(self):
        appt = self.build_appointment()
        appt.save()
        self.assertEqual(appt.status, Appointment.Status.PENDING)

    def test_service_must_belong_to_facility(self):
        appt = self.build_appointment(service=self.other_service)
        with self.assertRaises(ValidationError) as ctx:
            appt.full_clean()
        self.assertIn("service", ctx.exception.message_dict)

    def test_inactive_service_rejected_on_create(self):
        self.service.is_active = False
        self.service.save()
        with self.assertRaises(ValidationError) as ctx:
            self.build_appointment().full_clean()
        self.assertIn("service", ctx.exception.message_dict)

    def test_past_date_rejected_on_create(self):
        appt = self.build_appointment(preferred_date=timezone.localdate() - timedelta(days=1))
        with self.assertRaises(ValidationError) as ctx:
            appt.full_clean()
        self.assertIn("preferred_date", ctx.exception.message_dict)

    def test_staff_can_edit_existing_appointment_with_past_date(self):
        appt = self.build_appointment()
        appt.save()
        appt.preferred_date = timezone.localdate() - timedelta(days=5)
        appt.full_clean()

    def test_invalid_email_rejected(self):
        with self.assertRaises(ValidationError) as ctx:
            self.build_appointment(email="not-an-email").full_clean()
        self.assertIn("email", ctx.exception.message_dict)


class ConstraintTests(ModelFixtureMixin, TestCase):
    def test_department_name_unique_within_facility(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Department.objects.create(facility=self.facility, name="Outpatient")

    def test_same_department_name_allowed_in_other_facility(self):
        self.assertEqual(Department.objects.filter(name="Outpatient").count(), 2)

    def test_service_name_unique_within_department(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Service.objects.create(department=self.dept, name="General consultation")

    def test_status_check_constraint_rejects_unknown_value(self):
        appt = self.build_appointment(status="bogus")
        with self.assertRaises(IntegrityError), transaction.atomic():
            appt.save()

    def test_status_constraint_matches_status_choices(self):
        for status in Appointment.Status.values:
            self.build_appointment(status=status).save()

    def test_facility_with_appointments_cannot_be_deleted(self):
        from django.db.models import ProtectedError
        self.build_appointment().save()
        with self.assertRaises(ProtectedError):
            self.facility.delete()