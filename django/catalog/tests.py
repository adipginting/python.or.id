from datetime import datetime, timezone
from unittest.mock import patch
from django.core.management import call_command
from django.test import TestCase
from catalog.models import Event


class SiteTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch(
            "django.utils.timezone.now",
            return_value=datetime(2026, 12, 4, tzinfo=timezone.utc),
        ):
            call_command("seed_demo", verbosity=0)
            call_command("seed_demo", verbosity=0)

    def setUp(self):
        clock = patch(
            "django.utils.timezone.now",
            return_value=datetime(2026, 12, 5, tzinfo=timezone.utc),
        )
        clock.start()
        self.addCleanup(clock.stop)

    def test_navigation(self):
        for route in (
            "/",
            "/acara/",
            "/komunitas/",
            "/arsip/",
            "/admin/login/",
            "/kontribusi/",
            "/kode-etik/",
        ):
            self.assertEqual(self.client.get(route).status_code, 200, route)

    def test_event_city_timezone_and_draft(self):
        response = self.client.get(
            "/acara/", {"kota": "Kota Contoh", "format": "in_person"}
        )
        self.assertContains(response, "Kopdar Python Contoh")
        self.assertContains(response, "14.00")
        self.assertNotContains(response, "Lokakarya Python Contoh")
        self.assertEqual(self.client.get("/acara/demo-usulan/").status_code, 404)
        self.assertEqual(Event.objects.filter(slug="demo-usulan").count(), 1)

    def test_archives_and_redirect(self):
        self.assertRedirects(
            self.client.get("/contoh/pengumuman-lama.html"),
            "/arsip/demo-arsip-2017/",
            status_code=301,
        )
        response = self.client.get(
            "/arsip/", {"tahun": "2017", "kategori": "event_announcement"}
        )
        self.assertContains(response, "Pengumuman Pertemuan Contoh")
        self.assertNotContains(response, "Catatan lokakarya")
        self.assertContains(
            self.client.get("/arsip/", {"tahun": "tanpa-tanggal"}),
            "Panduan kontribusi contoh",
        )

    def test_canceled_rsvp_hidden(self):
        Event.objects.filter(slug="demo-batal").update(
            rsvp_url="https://example.org/rsvp"
        )
        response = self.client.get("/acara/demo-batal/")
        self.assertNotContains(response, "example.org/rsvp")
        self.assertContains(response, "Dibatalkan")
