"""Uji unduh invoice PDF pesanan (WeasyPrint).

Cakupan: gating (hanya setelah pembayaran diverifikasi), hak akses
(pemilik pesanan vs staf vs pihak lain), status DP/PELUNASAN, dan
render PDF itu sendiri (dilewati bila library sistem WeasyPrint belum
tersedia di mesin pengujian).
"""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking, BookingItem, BookingStatus
from payments.models import Payment, PaymentMethod, PaymentStatus, PaymentType
from services.models import Service, ServiceCategory

from .views_invoice import build_invoice_context, invoice_available

User = get_user_model()
STRONG = "KuatSekali123!"


def weasyprint_available():
    try:
        import weasyprint  # noqa: F401
        return True
    except OSError:
        return False


class InvoiceTestCase(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            "pelanggan1", "pelanggan1@x.local", STRONG, role="client",
            first_name="Sari", last_name="Melati",
        )
        self.staff = User.objects.create_user(
            "staf1", "staf1@x.local", STRONG, role="admin_bkmm",
        )
        self.other = User.objects.create_user(
            "pelanggan2", "pelanggan2@x.local", STRONG, role="client",
        )

        category = ServiceCategory.objects.create(name="Panggung")
        service = Service.objects.create(
            category=category, name="Dekorasi Panggung", price=Decimal("1000000"),
        )

        now = timezone.now()
        self.booking = Booking.objects.create(
            customer=self.customer,
            status=BookingStatus.CONFIRMED,
            event_start_at=now,
            event_location="Aula Utama",
            total_price=Decimal("1000000"),
        )
        BookingItem.objects.create(
            booking=self.booking, service=service, quantity=1,
        )
        self.url = reverse("pages:order_invoice", args=[self.booking.pk])

    def make_payment(self, amount, status=PaymentStatus.VERIFIED,
                     payment_type=PaymentType.DP):
        return Payment.objects.create(
            booking=self.booking,
            amount=amount,
            payment_type=payment_type,
            method=PaymentMethod.TRANSFER,
            status=status,
            paid_at=timezone.now(),
        )


class InvoiceAccessTests(InvoiceTestCase):
    def test_belum_ada_pembayaran_terverifikasi_belum_bisa_unduh(self):
        """Tanpa pembayaran terverifikasi, invoice belum tersedia."""
        self.make_payment(Decimal("500000"), status=PaymentStatus.PENDING)
        self.assertFalse(invoice_available(self.booking))

        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 302)
        self.assertIn(
            f"/orders/{self.booking.pk}/", resp.get("Location", ""),
        )

    def test_pembayaran_pending_saja_belum_buka_invoice(self):
        self.make_payment(Decimal("500000"), status=PaymentStatus.PENDING)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(invoice_available(self.booking))

    def test_pemilik_bisa_unduh_setelah_verifikasi(self):
        if not weasyprint_available():
            self.skipTest("WeasyPrint/GTK belum terpasang di mesin ini")
        self.make_payment(Decimal("500000"))
        self.assertTrue(invoice_available(self.booking))

        self.client.login(username="pelanggan1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Content-Type"], "application/pdf")
        self.assertIn(
            f'INVOICE-{self.booking.booking_code}.pdf',
            resp["Content-Disposition"],
        )
        if weasyprint_available():
            self.assertTrue(
                resp.content.startswith(b"%PDF"),
                "isi respons bukan PDF",
            )

    def test_pihak_lain_dapat_404(self):
        self.make_payment(Decimal("500000"))
        self.client.login(username="pelanggan2", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 404)

    def test_staf_bisa_unduh_invoice_pelanggan(self):
        if not weasyprint_available():
            self.skipTest("WeasyPrint/GTK belum terpasang di mesin ini")
        self.make_payment(Decimal("500000"))
        self.client.login(username="staf1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Content-Type"], "application/pdf")

    def test_tombol_unduh_muncul_hanya_setelah_verifikasi(self):
        self.client.login(username="pelanggan1", password=STRONG)
        resp = self.client.get(
            reverse("pages:order_detail", args=[self.booking.pk]),
            SERVER_NAME="127.0.0.1",
        )
        self.assertNotContains(resp, "Unduh Invoice")

        self.make_payment(Decimal("500000"))
        resp = self.client.get(
            reverse("pages:order_detail", args=[self.booking.pk]),
            SERVER_NAME="127.0.0.1",
        )
        self.assertContains(resp, "Unduh Invoice")


class InvoiceStatusTests(InvoiceTestCase):
    def test_status_dp_saat_belum_lunas(self):
        self.make_payment(Decimal("500000"), payment_type=PaymentType.DP)
        ctx = build_invoice_context(self.booking)
        self.assertEqual(ctx["status_label"], "DP")
        self.assertEqual(ctx["total_bayar"], Decimal("500000"))
        self.assertEqual(ctx["sisa_bayar"], Decimal("500000"))

    def test_status_pelunasan_saat_lunas(self):
        self.make_payment(Decimal("500000"), payment_type=PaymentType.DP)
        self.make_payment(
            Decimal("500000"), payment_type=PaymentType.PELUNASAN,
        )
        ctx = build_invoice_context(self.booking)
        self.assertEqual(ctx["status_label"], "PELUNASAN")
        self.assertEqual(ctx["sisa_bayar"], Decimal("0"))

    def test_pembayaran_ditolak_tidak_dihitung(self):
        self.make_payment(Decimal("500000"), status=PaymentStatus.REJECTED)
        self.assertFalse(invoice_available(self.booking))

    def test_nomor_invoice_pakai_kode_booking(self):
        ctx = build_invoice_context(self.booking)
        self.assertEqual(
            ctx["invoice_number"], f"INV-{self.booking.booking_code}",
        )
