from datetime import timedelta

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from core.models import Appointment
from core.tests.test_models import ModelFixtureMixin


class PublicPageTests(ModelFixtureMixin, TestCase):
    def test_public_pages_render(self):
        for name in ("home", "facility_list", "service_list", "appointment_request", "about", "contact"):
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_facility_search_by_name(self):
        r = self.client.get(reverse("facility_list"), {"q": "demo"})
        self.assertContains(r, "Demo Clinic")
        self.assertNotContains(r, "Other Clinic")

    def test_facility_filter_by_service(self):
        r = self.client.get(reverse("facility_list"), {"service": "dental care"})
        self.assertContains(r, "Other Clinic")
        self.assertNotContains(r, "Demo Clinic")

    def test_inactive_service_is_hidden(self):
        self.service.is_active = False
        self.service.save()
        self.assertNotContains(self.client.get(reverse("service_list")), "General consultation")

    def test_unknown_facility_returns_404(self):
        self.assertEqual(self.client.get(reverse("facility_detail", args=[99999])).status_code, 404)


class AppointmentSubmissionTests(ModelFixtureMixin, TestCase):
    def payload(self, **overrides):
        data = {
            "full_name": "Test Visitor",
            "email": "visitor@example.com",
            "facility": self.facility.pk,
            "service": self.service.pk,
            "preferred_date": (timezone.localdate() + timedelta(days=3)).isoformat(),
            "message": "",
        }
        data.update(overrides)
        return data

    def test_valid_submission_creates_pending_request(self):
        r = self.client.post(reverse("appointment_request"), self.payload())
        self.assertRedirects(r, reverse("appointment_thanks"))
        self.assertEqual(Appointment.objects.get().status, Appointment.Status.PENDING)
        self.assertContains(self.client.get(reverse("appointment_thanks")), "Test Visitor")

    def test_service_from_other_facility_is_rejected(self):
        r = self.client.post(reverse("appointment_request"), self.payload(service=self.other_service.pk))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "not offered at the selected facility")
        self.assertEqual(Appointment.objects.count(), 0)

    def test_past_date_is_rejected(self):
        past = (timezone.localdate() - timedelta(days=1)).isoformat()
        r = self.client.post(reverse("appointment_request"), self.payload(preferred_date=past))
        self.assertContains(r, "cannot be in the past")
        self.assertEqual(Appointment.objects.count(), 0)

    def test_thanks_page_without_submission_redirects(self):
        self.assertRedirects(self.client.get(reverse("appointment_thanks")), reverse("appointment_request"))

    def test_csrf_is_enforced(self):
        strict = Client(enforce_csrf_checks=True)
        r = strict.post(reverse("appointment_request"), self.payload())
        self.assertEqual(r.status_code, 403)
        self.assertEqual(Appointment.objects.count(), 0)