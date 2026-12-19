"""Tests booking: pembuatan oleh client, scoping, dan perubahan status."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from accounts.models import Role
from services.models import Service, ServiceCategory

User = get_user_model()


class BookingFlowTests(APITestCase):
    def setUp(self):
        self.client_user = User.objects.create_user("client1", "c1@x.local", "Kuat12345!", role=Role.CLIENT)
        self.other_user = User.objects.create_user("client2", "c2@x.local", "Kuat12345!", role=Role.CLIENT)
        self.admin_user = User.objects.create_user("adminbkmm", "a@x.local", "Kuat12345!", role=Role.ADMIN_BKMM)
        category = ServiceCategory.objects.create(name="Tari")
        self.service = Service.objects.create(
            category=category, name="Tari Klasik", price=Decimal("150000"), description="x"
        )
        self.payload = {
            "event_start_at": "2026-12-20T09:00:00+07:00",
            "event_end_at": "2026-12-20T12:00:00+07:00",
            "event_location": "Gedung Sate",
            "items": [{"service": self.service.pk, "quantity": 2}],
        }

    def _create_booking(self, user):
        self.client.force_authenticate(user)
        return self.client.post("/api/bookings/", self.payload, format="json")

    def test_client_buat_booking_total_dan_kode_otomatis(self):
        resp = self._create_booking(self.client_user)
        self.assertEqual(resp.status_code, 201)
        self.assertTrue(resp.data["booking_code"].startswith("BK-"))
        self.assertEqual(resp.data["status"], "pending")
        self.assertEqual(Decimal(resp.data["total_price"]), Decimal("300000"))
        self.assertEqual(resp.data["items"][0]["item_name"], "Tari Klasik")

    def test_booking_orang_lain_tidak_terlihat(self):
        self._create_booking(self.client_user)
        self.client.force_authenticate(self.other_user)
        listing = self.client.get("/api/bookings/")
        self.assertEqual(listing.data["count"], 0)

    def test_admin_ubah_status_dan_riwayat(self):
        created = self._create_booking(self.client_user).data
        self.client.force_authenticate(self.admin_user)
        resp = self.client.post(
            f"/api/bookings/{created['id']}/change-status/",
            {"status": "confirmed", "note": "logo dibayar"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["booking"]["status"], "confirmed")

        history = self.client.get(f"/api/bookings/{created['id']}/status-history/")
        self.assertEqual(history.data[0]["status"], "confirmed")

    def test_transisi_tidak_sah_ditolak(self):
        created = self._create_booking(self.client_user).data
        self.client.force_authenticate(self.admin_user)
        resp = self.client.post(
            f"/api/bookings/{created['id']}/change-status/",
            {"status": "completed"},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)

    def test_client_tidak_bisa_ubah_status(self):
        created = self._create_booking(self.client_user).data
        resp = self.client.post(
            f"/api/bookings/{created['id']}/change-status/",
            {"status": "confirmed"},
            format="json",
        )
        self.assertEqual(resp.status_code, 403)

    def test_item_harus_tepat_satu_sumber(self):
        self.client.force_authenticate(self.client_user)
        payload = {**self.payload, "items": [{"quantity": 1}]}
        resp = self.client.post("/api/bookings/", payload, format="json")
        self.assertEqual(resp.status_code, 400)
