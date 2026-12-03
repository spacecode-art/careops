from unittest.mock import patch

from django.db import OperationalError
from django.test import TestCase


class LivenessTests(TestCase):
    def test_live_returns_ok(self):
        r = self.client.get("/health/live/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"status": "ok"})

    def test_live_is_not_cached(self):
        self.assertIn("no-cache", self.client.get("/health/live/")["Cache-Control"])

    def test_live_rejects_post(self):
        self.assertEqual(self.client.post("/health/live/").status_code, 405)


class ReadinessTests(TestCase):
    def test_ready_ok_when_database_is_up(self):
        r = self.client.get("/health/ready/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["checks"]["database"], "ok")

    def test_ready_returns_503_when_database_is_down(self):
        with patch("core.health.connection") as conn:
            conn.cursor.side_effect = OperationalError("connection refused")
            r = self.client.get("/health/ready/")
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.json()["checks"]["database"], "fail")

    def test_ready_does_not_leak_error_details(self):
        with patch("core.health.connection") as conn:
            conn.cursor.side_effect = OperationalError("password authentication failed")
            r = self.client.get("/health/ready/")
        self.assertNotIn("password", r.content.decode())

    def test_live_still_ok_when_database_is_down(self):
        with patch("core.health.connection") as conn:
            conn.cursor.side_effect = OperationalError("down")
            self.assertEqual(self.client.get("/health/live/").status_code, 200)


class MetricsTests(TestCase):
    def test_metrics_endpoint_serves_prometheus_format(self):
        self.client.get("/health/live/")
        r = self.client.get("/metrics")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"django_http_requests", r.content)