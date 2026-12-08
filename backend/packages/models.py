"""Paket bundel layanan dan komposisinya."""

from django.core.validators import MinValueValidator
from django.db import models


class ServicePackage(models.Model):
    name = models.CharField("nama paket", max_length=150, unique=True)
    description = models.TextField("deskripsi", blank=True)
    price = models.DecimalField(
        "harga", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )
    duration_minutes = models.PositiveIntegerField("durasi (menit)", null=True, blank=True)
    is_active = models.BooleanField("aktif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class PackageItem(models.Model):
    package = models.ForeignKey(
        ServicePackage,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="paket",
    )
    service = models.ForeignKey(
        "services.Service",
        on_delete=models.PROTECT,
        related_name="package_items",
        verbose_name="layanan",
    )
    quantity = models.PositiveIntegerField("jumlah", default=1)
    notes = models.TextField("catatan", blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["package", "service"], name="unique_package_service"),
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name="package_item_qty_gte_1"),
        ]

    def __str__(self):
        return f"{self.quantity}x {self.service.name} di {self.package.name}"
