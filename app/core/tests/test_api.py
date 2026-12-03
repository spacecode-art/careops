from datetime import timedelta
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from core.api import AppointmentSubmitThrottle
from core.models import Appointment
from core.tests.test_models import ModelFixtureMixin


class ApiTestBase(ModelFixtureMixin, TestCase):
    def setUp(self):
        cache.clear()  # throttle counters live in the cache
        self.api = APIClient()

    def payload(self, **overrides):
        data = {
            "full_name": "Api Visitor",
            "email": "api@example.com",
            "facility": self.facility.pk,
            "service": self.service.pk,
            "preferred_date": (timezone.localdate() + timedelta(days=2)).isoformat(),
        }
        data.update(overrides)
        return data


class ReadEndpointTests(ApiTestBase):
    def test_facility_list_is_public(self):
        r = self.api.get("/api/facilities/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["count"], 2)

    def test_facility_detail_includes_nested_services(self):
        r = self.api.get(f"/api/facilities/{self.facility.pk}/")
        self.assertEqual(r.json()["departments"][0]["services"][0]["name"], "General consultation")

    def test_service_list_hides_inactive(self):
        self.service.is_active = False
        self.service.save()
        names = [s["name"] for s in self.api.get("/api/services/").json()["results"]]
        self.assertNotIn("General consultation", names)

    def test_inactive_service_detail_is_404(self):
        self.service.is_active = False
        self.service.save()
        self.assertEqual(self.api.get(f"/api/services/{self.service.pk}/").status_code, 404)

    def test_unknown_facility_is_404(self):
        self.assertEqual(self.api.get("/api/facilities/99999/").status_code, 404)

    def test_anonymous_cannot_write_facilities(self):
        for method in ("post", "put", "patch", "delete"):
            with self.subTest(method=method):
                r = getattr(self.api, method)(f"/api/facilities/{self.facility.pk}/", {})
                self.assertEqual(r.status_code, 405)


class AppointmentApiTests(ApiTestBase):
    def test_valid_post_creates_pending_appointment(self):
        r = self.api.post("/api/appointments/", self.payload(), format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Appointment.objects.get().status, Appointment.Status.PENDING)
        self.assertNotIn("email", r.json())

    def test_client_cannot_set_status(self):
        self.api.post("/api/appointments/", self.payload(status="completed"), format="json")
        self.assertEqual(Appointment.objects.get().status, Appointment.Status.PENDING)

    def test_service_from_other_facility_is_rejected(self):
        r = self.api.post("/api/appointments/", self.payload(service=self.other_service.pk), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("service", r.json())
        self.assertEqual(Appointment.objects.count(), 0)

    def test_past_date_is_rejected(self):
        past = (timezone.localdate() - timedelta(days=1)).isoformat()
        r = self.api.post("/api/appointments/", self.payload(preferred_date=past), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("preferred_date", r.json())

    def test_missing_fields_are_rejected(self):
        r = self.api.post("/api/appointments/", {}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_appointments_cannot_be_listed_publicly(self):
        self.assertEqual(self.api.get("/api/appointments/").status_code, 405)

    def test_submissions_are_throttled(self):
        with patch.object(AppointmentSubmitThrottle, "THROTTLE_RATES", {"appointment_submit": "2/min"}):
            codes = [
                self.api.post("/api/appointments/", self.payload(), format="json").status_code
                for _ in range(3)
            ]
        self.assertEqual(codes, [201, 201, 429])