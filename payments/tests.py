"""Tests pembayaran: pembuatan oleh client dan verifikasi admin."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import Role
from bookings.models import Booking

User = get_user_model()


class PaymentFlowTests(APITestCase):
    def setUp(self):
        self.client_user = User.objects.create_user("client1", "c1@x.local", "Kuat12345!", role=Role.CLIENT)
        self.admin_user = User.objects.create_user("adminbkmm", "a@x.local", "Kuat12345!", role=Role.ADMIN_BKMM)
        self.booking = Booking.objects.create(
            customer=self.client_user,
            event_start_at=timezone.now(),
            event_location="Bandung",
            total_price=Decimal("300000"),
        )

    def test_client_buat_pembayaran_pending_lalu_admin_verifikasi(self):
        self.client.force_authenticate(self.client_user)
        resp = self.client.post(
            "/api/payments/",
            {
                "booking": self.booking.pk,
                "amount": "100000",
                "payment_type": "dp",
                "method": "transfer",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data["status"], "pending")
        payment_id = resp.data["id"]

        # Client tidak boleh memverifikasi pembayaran sendiri.
        forbidden = self.client.post(f"/api/payments/{payment_id}/verify/")
        self.assertEqual(forbidden.status_code, 403)

        self.client.force_authenticate(self.admin_user)
        verified = self.client.post(f"/api/payments/{payment_id}/verify/")
        self.assertEqual(verified.status_code, 200)
        self.assertEqual(verified.data["status"], "verified")
        self.assertEqual(verified.data["verified_by"], self.admin_user.pk)

        # Verifikasi kedua harus ditolak.
        again = self.client.post(f"/api/payments/{payment_id}/verify/")
        self.assertEqual(again.status_code, 400)
