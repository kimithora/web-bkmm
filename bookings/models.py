"""Pemesanan layanan/paket oleh client atau PIC kampus."""

import uuid
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class BookingStatus(models.TextChoices):
    PENDING = "pending", "Menunggu konfirmasi"
    CONFIRMED = "confirmed", "Terkonfirmasi"
    CANCELLED = "cancelled", "Dibatalkan"
    COMPLETED = "completed", "Selesai"


# Transisi status yang sah: pending -> confirmed -> completed; pending/confirmed -> cancelled.
STATUS_TRANSITIONS = {
    BookingStatus.PENDING: {BookingStatus.CONFIRMED, BookingStatus.CANCELLED},
    BookingStatus.CONFIRMED: {BookingStatus.COMPLETED, BookingStatus.CANCELLED},
    BookingStatus.CANCELLED: set(),
    BookingStatus.COMPLETED: set(),
}


def generate_booking_code():
    return f"BK-{uuid.uuid4().hex[:8].upper()}"


class Booking(models.Model):
    booking_code = models.CharField(
        "kode booking", max_length=20, unique=True, blank=True
    )
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="bookings",
        limit_choices_to={"role__in": ["client", "pic_kampus"]},
        verbose_name="pemesan",
    )
    status = models.CharField(
        "status", max_length=20, choices=BookingStatus.choices, default=BookingStatus.PENDING
    )
    event_start_at = models.DateTimeField("mulai acara")
    event_end_at = models.DateTimeField("selesai acara", null=True, blank=True)
    event_location = models.CharField("lokasi acara", max_length=255)
    notes = models.TextField("catatan", blank=True)
    total_price = models.DecimalField(
        "total harga", max_digits=12, decimal_places=2, default=Decimal("0")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        super().clean()
        if self.event_end_at and self.event_start_at and self.event_end_at <= self.event_start_at:
            raise ValidationError({"event_end_at": "Waktu selesai harus setelah waktu mulai."})

    def save(self, *args, **kwargs):
        if not self.booking_code:
            self.booking_code = generate_booking_code()
            while Booking.objects.filter(booking_code=self.booking_code).exists():
                self.booking_code = generate_booking_code()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.booking_code} — {self.customer.username} ({self.get_status_display()})"


class BookingItem(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="items")
    # Tepat satu dari service/package harus diisi (divalidasi serializer + constraint DB).
    service = models.ForeignKey(
        "services.Service",
        on_delete=models.PROTECT,
        related_name="booking_items",
        null=True,
        blank=True,
    )
    package = models.ForeignKey(
        "packages.ServicePackage",
        on_delete=models.PROTECT,
        related_name="booking_items",
        null=True,
        blank=True,
    )
    item_name = models.CharField("nama item", max_length=150, blank=True)
    quantity = models.PositiveIntegerField("jumlah", default=1)
    unit_price = models.DecimalField(
        "harga satuan", max_digits=12, decimal_places=2, null=True, blank=True
    )
    subtotal = models.DecimalField(
        "subtotal", max_digits=12, decimal_places=2, default=Decimal("0")
    )
    notes = models.TextField("catatan", blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(service__isnull=False, package__isnull=True)
                | models.Q(service__isnull=True, package__isnull=False),
                name="booking_item_exactly_one_source",
            ),
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name="booking_item_qty_gte_1"),
        ]

    def save(self, *args, **kwargs):
        source = self.service or self.package
        if source is not None:
            if not self.item_name:
                self.item_name = source.name
            if self.unit_price is None:
                self.unit_price = source.price
        if self.unit_price is not None:
            self.subtotal = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quantity}x {self.item_name} ({self.booking.booking_code})"


class BookingStatusHistory(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="status_histories")
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="booking_status_changes",
        null=True,
        blank=True,
    )
    status = models.CharField("status", max_length=20, choices=BookingStatus.choices)
    note = models.TextField("catatan", blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["changed_at", "id"]
        verbose_name = "riwayat status booking"
        verbose_name_plural = "riwayat status booking"

    def __str__(self):
        return f"{self.booking.booking_code} -> {self.status} ({self.changed_at:%Y-%m-%d %H:%M})"


class ReviewSentiment(models.TextChoices):
    POSITIVE = "positive", "Positif"
    NEGATIVE = "negative", "Negatif"
    NEUTRAL = "neutral", "Netral"


class Review(models.Model):
    """Ulasan pelanggan setelah pesanan selesai, plus hasil analisis sentimen.

    Satu ulasan per pesanan (``OneToOne``). ``sentiment`` dan ``score``
    dihitung oleh :mod:`bookings.sentiment` saat ulasan dikirim/diedit.
    """

    booking = models.OneToOneField(
        Booking, on_delete=models.CASCADE, related_name="review",
        verbose_name="pesanan",
    )
    rating = models.PositiveSmallIntegerField("rating", default=5)
    comment = models.TextField("ulasan")
    sentiment = models.CharField(
        "sentimen", max_length=20, choices=ReviewSentiment.choices,
        default=ReviewSentiment.NEUTRAL,
    )
    score = models.FloatField("skor sentimen", default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=5),
                name="review_rating_1_5",
            ),
        ]
        verbose_name = "ulasan"
        verbose_name_plural = "ulasan"

    def __str__(self):
        return f"Ulasan {self.booking.booking_code} ({self.sentiment})"

    @property
    def sentiment_label(self):
        from .sentiment import label_id

        return label_id(self.sentiment)

    @property
    def stars(self):
        """Bintang penuh/kosong untuk tampilan (mis. ★★★★☆)."""
        rating = self.rating or 0
        return "★" * rating + "☆" * (5 - rating)
