"""Grup seniman, anggota grup, dan jadwal kegiatan."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class GroupType(models.TextChoices):
    TARI = "tari", "Tari"
    MUSIK = "musik", "Musik"
    CAMPURAN = "campuran", "Campuran"


class MemberRole(models.TextChoices):
    PENARI = "penari", "Penari"
    PEMUSIK = "pemusik", "Pemusik"
    PIMPINAN = "pimpinan", "Pimpinan"


class ScheduleStatus(models.TextChoices):
    SCHEDULED = "scheduled", "Terjadwal"
    DONE = "done", "Selesai"
    CANCELLED = "cancelled", "Dibatalkan"


class ArtistGroup(models.Model):
    name = models.CharField("nama grup", max_length=150, unique=True)
    group_type = models.CharField("jenis grup", max_length=20, choices=GroupType.choices)
    leader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="led_groups",
        null=True,
        blank=True,
        verbose_name="pimpinan",
    )
    description = models.TextField("deskripsi", blank=True)
    is_active = models.BooleanField("aktif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class GroupMember(models.Model):
    group = models.ForeignKey(ArtistGroup, on_delete=models.CASCADE, related_name="members")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="group_memberships"
    )
    role_in_group = models.CharField(
        "peran di grup", max_length=20, choices=MemberRole.choices, default=MemberRole.PENARI
    )
    joined_at = models.DateField("tanggal bergabung", null=True, blank=True)
    is_active = models.BooleanField("aktif", default=True)

    class Meta:
        ordering = ["group__name", "user__username"]
        constraints = [
            models.UniqueConstraint(fields=["group", "user"], name="unique_group_member"),
        ]

    def __str__(self):
        return f"{self.user.username} — {self.group.name}"


class Schedule(models.Model):
    group = models.ForeignKey(ArtistGroup, on_delete=models.PROTECT, related_name="schedules")
    booking = models.ForeignKey(
        "bookings.Booking",
        on_delete=models.CASCADE,
        related_name="schedules",
        null=True,
        blank=True,
        help_text="Kosongkan untuk kegiatan internal (mis. latihan).",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="created_schedules",
        null=True,
        blank=True,
    )
    title = models.CharField("judul", max_length=200)
    start_at = models.DateTimeField("mulai")
    end_at = models.DateTimeField("selesai")
    location = models.CharField("lokasi", max_length=255)
    status = models.CharField(
        "status", max_length=20, choices=ScheduleStatus.choices, default=ScheduleStatus.SCHEDULED
    )
    notes = models.TextField("catatan", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_at"]

    def clean(self):
        super().clean()
        if self.end_at and self.start_at and self.end_at <= self.start_at:
            raise ValidationError({"end_at": "Waktu selesai harus setelah waktu mulai."})

    def __str__(self):
        return f"{self.title} ({self.start_at:%Y-%m-%d %H:%M})"
