"""Kategori, barang inventaris, dan reservasi perlengkapan per booking."""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class ItemCondition(models.TextChoices):
    BAIK = "baik", "Baik"
    RUSAK = "rusak", "Rusak"
    MAINTENANCE = "maintenance", "Maintenance"


class ReservationStatus(models.TextChoices):
    RESERVED = "reserved", "Direservasi"
    IN_USE = "in_use", "Dipakai"
    RETURNED = "returned", "Dikembalikan"
    CANCELLED = "cancelled", "Dibatalkan"


class InventoryCategory(models.Model):
    name = models.CharField("nama kategori", max_length=100, unique=True)
    description = models.TextField("deskripsi", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "kategori inventaris"
        verbose_name_plural = "kategori inventaris"

    def __str__(self):
        return self.name


class InventoryItem(models.Model):
    category = models.ForeignKey(
        InventoryCategory,
        on_delete=models.PROTECT,
        related_name="items",
        verbose_name="kategori",
    )
    owner = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        related_name="inventory_items",
        null=True,
        blank=True,
        verbose_name="pemilik (PIC kampus)",
        help_text="Kosongkan untuk inventaris milik BKMM. Isi jika barang milik kampus.",
    )
    owner_campus = models.CharField("kampus pemilik", max_length=150, blank=True)
    sku = models.CharField("SKU", max_length=50, unique=True)
    name = models.CharField("nama barang", max_length=150)
    description = models.TextField("deskripsi", blank=True)
    stock_total = models.PositiveIntegerField("stok total", default=0)
    rental_price_per_day = models.DecimalField(
        "harga sewa/hari", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    condition_status = models.CharField(
        "kondisi", max_length=20, choices=ItemCondition.choices, default=ItemCondition.BAIK
    )
    image = models.ImageField("gambar", upload_to="inventory/", null=True, blank=True)
    is_active = models.BooleanField("aktif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category__name", "name"]

    def __str__(self):
        owner = f" [{self.owner_campus}]" if self.owner_campus else ""
        return f"{self.sku} - {self.name}{owner}"


class InventoryReservation(models.Model):
    booking = models.ForeignKey(
        "bookings.Booking", on_delete=models.CASCADE, related_name="inventory_reservations"
    )
    item = models.ForeignKey(
        InventoryItem, on_delete=models.PROTECT, related_name="reservations", verbose_name="barang"
    )
    quantity = models.PositiveIntegerField("jumlah", default=1)
    unit_price_per_day = models.DecimalField(
        "harga/hari saat reservasi",
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )
    reserved_from = models.DateField("dari tanggal")
    reserved_to = models.DateField("sampai tanggal")
    returned_at = models.DateTimeField("dikembalikan pada", null=True, blank=True)
    status = models.CharField(
        "status", max_length=20, choices=ReservationStatus.choices, default=ReservationStatus.RESERVED
    )
    notes = models.TextField("catatan", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name="reservation_qty_gte_1"),
        ]

    def clean(self):
        super().clean()
        if self.reserved_from and self.reserved_to and self.reserved_to < self.reserved_from:
            raise ValidationError({"reserved_to": "Tanggal selesai tidak boleh sebelum tanggal mulai."})

    @property
    def duration_days(self):
        if self.reserved_from and self.reserved_to:
            return (self.reserved_to - self.reserved_from).days + 1
        return 1

    @property
    def subtotal(self):
        if self.unit_price_per_day is None:
            return Decimal("0")
        return self.unit_price_per_day * self.quantity * self.duration_days

    def save(self, *args, **kwargs):
        if self.unit_price_per_day is None and self.item_id:
            self.unit_price_per_day = self.item.rental_price_per_day
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.item.name} x{self.quantity} ({self.reserved_from} s/d {self.reserved_to})"


class CampusLoanStatus(models.TextChoices):
    PENDING = "pending", "Menunggu persetujuan"
    APPROVED = "approved", "Disetujui"
    REJECTED = "rejected", "Ditolak"
    BORROWED = "borrowed", "Sedang dipinjam"
    RETURNED = "returned", "Dikembalikan"
    CANCELLED = "cancelled", "Dibatalkan"


def generate_loan_code():
    import uuid

    return f"LN-{uuid.uuid4().hex[:8].upper()}"


class CampusLoan(models.Model):
    """Peminjaman perlengkapan antar kampus (diajukan oleh PIC kampus)."""

    loan_code = models.CharField("kode peminjaman", max_length=20, unique=True, blank=True)
    borrower = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="campus_loans",
        verbose_name="pemohon",
    )
    borrower_campus = models.CharField("kampus peminjam", max_length=150)
    item = models.ForeignKey(
        InventoryItem,
        on_delete=models.PROTECT,
        related_name="campus_loans",
        verbose_name="barang",
    )
    quantity = models.PositiveIntegerField("jumlah", default=1)
    requested_from = models.DateField("tanggal pinjam")
    requested_to = models.DateField("tanggal kembali")
    purpose = models.TextField("keperluan")
    request_letter = models.FileField(
        "surat peminjaman",
        upload_to="loan_letters/",
        null=True,
        blank=True,
        help_text="Opsional. Unggah surat peminjaman (PDF/gambar).",
    )
    status = models.CharField(
        "status",
        max_length=20,
        choices=CampusLoanStatus.choices,
        default=CampusLoanStatus.PENDING,
    )
    admin_note = models.TextField("catatan admin", blank=True)
    approved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        related_name="approved_campus_loans",
        null=True,
        blank=True,
        verbose_name="disetujui oleh",
    )
    actual_returned_at = models.DateTimeField("dikembalikan pada", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "peminjaman antar kampus"
        verbose_name_plural = "peminjaman antar kampus"
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name="campus_loan_qty_gte_1"),
        ]

    def clean(self):
        super().clean()
        if self.requested_from and self.requested_to and self.requested_to < self.requested_from:
            raise ValidationError({"requested_to": "Tanggal kembali tidak boleh sebelum tanggal pinjam."})

    def save(self, *args, **kwargs):
        if not self.loan_code:
            code = generate_loan_code()
            while CampusLoan.objects.filter(loan_code=code).exists():
                code = generate_loan_code()
            self.loan_code = code
        super().save(*args, **kwargs)

    @property
    def duration_days(self):
        if self.requested_from and self.requested_to:
            return (self.requested_to - self.requested_from).days + 1
        return 1

    @property
    def is_active_loan(self):
        return self.status in {
            CampusLoanStatus.PENDING,
            CampusLoanStatus.APPROVED,
            CampusLoanStatus.BORROWED,
        }

    def __str__(self):
        return f"{self.loan_code} - {self.borrower_campus} ({self.item.name})"