"""Arsip laporan operasional yang dihasilkan staf."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class ReportType(models.TextChoices):
    PENDAPATAN = "pendapatan", "Pendapatan"
    BOOKING = "booking", "Booking"
    INVENTARIS = "inventaris", "Inventaris"
    JADWAL = "jadwal", "Jadwal"


class Report(models.Model):
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="generated_reports",
        null=True,
        blank=True,
    )
    title = models.CharField("judul laporan", max_length=200)
    report_type = models.CharField("jenis laporan", max_length=20, choices=ReportType.choices)
    period_start = models.DateField("periode mulai", null=True, blank=True)
    period_end = models.DateField("periode selesai")
    file = models.FileField("file hasil export", upload_to="reports/", null=True, blank=True)
    summary = models.TextField("ringkasan", blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-generated_at"]

    def clean(self):
        super().clean()
        if self.period_start and self.period_end and self.period_end < self.period_start:
            raise ValidationError({"period_end": "Tanggal periode selesai tidak boleh sebelum mulai."})

    def __str__(self):
        return f"{self.title} ({self.get_report_type_display()})"
