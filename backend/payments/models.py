"""Pembayaran DP/pelunasan beserta bukti dan verifikasinya."""

import uuid

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class PaymentType(models.TextChoices):
    DP = "dp", "DP"
    PELUNASAN = "pelunasan", "Pelunasan"


class PaymentMethod(models.TextChoices):
    TRANSFER = "transfer", "Transfer bank"
    TUNAI = "tunai", "Tunai"
    QRIS = "qris", "QRIS"
    E_WALLET = "e-wallet", "E-wallet"


class PaymentStatus(models.TextChoices):
    PENDING = "pending", "Menunggu verifikasi"
    VERIFIED = "verified", "Terverifikasi"
    REJECTED = "rejected", "Ditolak"
    EXPIRED = "expired", "Kedaluwarsa"


def generate_payment_code():
    return f"PAY-{uuid.uuid4().hex[:8].upper()}"


class Payment(models.Model):
    booking = models.ForeignKey(
        "bookings.Booking", on_delete=models.PROTECT, related_name="payments"
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="verified_payments",
        null=True,
        blank=True,
    )
    payment_code = models.CharField("kode pembayaran", max_length=30, unique=True, blank=True)
    amount = models.DecimalField(
        "jumlah", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    payment_type = models.CharField("jenis", max_length=20, choices=PaymentType.choices)
    method = models.CharField("metode", max_length=20, choices=PaymentMethod.choices)
    status = models.CharField(
        "status", max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING
    )
    proof_image = models.ImageField("bukti pembayaran", upload_to="payments/proofs/", null=True, blank=True)
    paid_at = models.DateTimeField("tanggal bayar", null=True, blank=True)
    verified_at = models.DateTimeField("tanggal verifikasi", null=True, blank=True)
    notes = models.TextField("catatan", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.payment_code:
            self.payment_code = generate_payment_code()
            while Payment.objects.filter(payment_code=self.payment_code).exists():
                self.payment_code = generate_payment_code()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.payment_code} — {self.booking.booking_code} ({self.get_status_display()})"
