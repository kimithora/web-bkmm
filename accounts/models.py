"""Model user kustom dan profil pengguna aplikasi accounts.

Role adalah sumber kebenaran (source of truth) untuk flag bawaan Django:
- ``superadmin``  -> ``is_superuser=True`` dan ``is_staff=True``
- ``admin_bkmm``  -> ``is_staff=True`` (bisa masuk Django admin)
- ``client`` / ``pic_kampus`` -> keduanya ``False``
Sinkronisasi flag dilakukan di :meth:`User.save`.
"""

from django.contrib.auth.models import AbstractUser, UserManager as DjangoUserManager
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Role(models.TextChoices):
    SUPERADMIN = "superadmin", "Superadmin"
    ADMIN_BKMM = "admin_bkmm", "Admin BKMM"
    CLIENT = "client", "Client"
    PIC_KAMPUS = "pic_kampus", "PIC Kampus"


class UserManager(DjangoUserManager):
    """Manager kustom agar createsuperuser otomatis ber-role superadmin."""

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", Role.SUPERADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields.get("role") != Role.SUPERADMIN:
            raise ValueError("Superuser harus memiliki role 'superadmin'.")
        return super().create_superuser(username, email=email, password=password, **extra_fields)


class User(AbstractUser):
    email = models.EmailField("email address", unique=True)
    role = models.CharField("role", max_length=20, choices=Role.choices, default=Role.CLIENT)

    objects = UserManager()

    class Meta:
        ordering = ["username"]

    def save(self, *args, **kwargs):
        # Role menentukan flag staff/superuser, bukan sebaliknya.
        if self.role == Role.SUPERADMIN:
            self.is_staff = True
            self.is_superuser = True
        elif self.role == Role.ADMIN_BKMM:
            self.is_staff = True
            self.is_superuser = False
        else:  # client & pic_kampus
            self.is_staff = False
            self.is_superuser = False
        super().save(*args, **kwargs)

    # -- helper role -------------------------------------------------
    @property
    def is_superadmin(self):
        return self.role == Role.SUPERADMIN

    @property
    def is_admin_bkmm(self):
        return self.role == Role.ADMIN_BKMM

    @property
    def is_client(self):
        return self.role == Role.CLIENT

    @property
    def is_pic_kampus(self):
        return self.role == Role.PIC_KAMPUS

    @property
    def is_admin_level(self):
        """Level staf pengelola: superadmin atau admin BKMM."""
        return self.role in (Role.SUPERADMIN, Role.ADMIN_BKMM)

    @property
    def is_customer_level(self):
        """Level pengguna layanan: client atau PIC kampus."""
        return self.role in (Role.CLIENT, Role.PIC_KAMPUS)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class UserProfile(models.Model):
    """Profil satu-satu untuk semua role (pengganti CUSTOMER_PROFILES di ERD)."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    phone = models.CharField("telepon", max_length=20, blank=True)
    address = models.TextField("alamat", blank=True)
    birth_date = models.DateField("tanggal lahir", null=True, blank=True)
    # Nama kampus/organisasi — wajib diisi untuk role PIC kampus.
    campus_name = models.CharField("nama kampus", max_length=150, blank=True)
    # Surat rekomendasi dari kampus asal — wajib untuk PIC kampus saat pendaftaran publik.
    rekomendasi_pdf = models.FileField(
        "surat rekomendasi kampus",
        upload_to="rekomendasi/",
        blank=True,
        null=True,
        help_text="Wajib diunggah oleh PIC kampus saat mendaftar; hanya dapat dilihat oleh admin/superadmin.",
    )
    # Akun PIC kampus hanya dapat login setelah disetujui admin atau superadmin.
    is_approved = models.BooleanField(
        "disetujui admin",
        default=False,
        help_text="Diatur True oleh admin/superadmin setelah meninjau surat rekomendasi kampus.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        if self.user_id and self.user.role == Role.PIC_KAMPUS and not self.campus_name.strip():
            raise ValidationError({"campus_name": "PIC kampus wajib mengisi nama kampus."})

    def __str__(self):
        return f"Profil {self.user.username}"


class OTPPurpose(models.TextChoices):
    REGISTRATION = "registration", "Verifikasi registrasi"
    PASSWORD_RESET = "password_reset", "Reset password"


class EmailOTPChallenge(models.Model):
    """Tantangan OTP email. Kode asli TIDAK pernah disimpan — hanya digest HMAC-SHA256.

    Siklus hidup: dibuat (issue) → terverifikasi/dikonsumsi, kedaluwarsa (5 menit),
    atau terkunci setelah 5 percobaan salah. Untuk ``password_reset``, setelah OTP
    benar challenge menyimpan digest token reset sekali pakai (berlaku 10 menit)
    yang ditukar dengan password baru.
    """

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="otp_challenges",
        verbose_name="pengguna",
    )
    purpose = models.CharField("tujuan", max_length=20, choices=OTPPurpose.choices)
    code_digest = models.CharField("digest OTP", max_length=64)
    attempts = models.PositiveIntegerField("percobaan gagal", default=0)
    expires_at = models.DateTimeField("kedaluwarsa pada")
    consumed_at = models.DateTimeField("dikonsumsi pada", null=True, blank=True)
    # Grant reset password (hanya purpose password_reset, setelah OTP benar).
    reset_token_digest = models.CharField("digest token reset", max_length=64, blank=True)
    reset_expires_at = models.DateTimeField("token reset kedaluwarsa pada", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "tantangan OTP email"
        verbose_name_plural = "tantangan OTP email"
        indexes = [
            models.Index(fields=["user", "purpose", "-created_at"], name="otp_user_purpose_idx"),
        ]

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    @property
    def is_usable(self):
        return self.consumed_at is None and not self.is_expired

    def __str__(self):
        return f"OTP {self.get_purpose_display()} untuk {self.user.username} ({self.created_at:%Y-%m-%d %H:%M})"


class SecurityEvent(models.TextChoices):
    LOGIN_SUCCEEDED = "login_succeeded", "Login berhasil"
    LOGIN_FAILED = "login_failed", "Login gagal"
    LOGOUT = "logout", "Logout"
    REGISTRATION_STARTED = "registration_started", "Registrasi dimulai"
    REGISTRATION_VERIFIED = "registration_verified", "Registrasi terverifikasi"
    OTP_REQUESTED = "otp_requested", "OTP diminta"
    OTP_VERIFICATION_FAILED = "otp_verification_failed", "Verifikasi OTP gagal"
    OTP_VERIFIED = "otp_verified", "OTP terverifikasi"
    PASSWORD_RESET_OTP_VERIFIED = "password_reset_otp_verified", "OTP reset password benar"
    PASSWORD_RESET_COMPLETED = "password_reset_completed", "Reset password selesai"
    PASSWORD_CHANGED = "password_changed", "Password diubah"


class SecurityAuditLog(models.Model):
    """Catatan aktivitas keamanan. Password/OTP tidak pernah dicatat di sini."""

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="security_audit_logs",
        null=True,
        blank=True,
    )
    event_type = models.CharField("jenis kejadian", max_length=40, choices=SecurityEvent.choices)
    email = models.EmailField("email terkait", blank=True)
    ip_address = models.GenericIPAddressField("alamat IP", null=True, blank=True)
    user_agent = models.CharField("user agent", max_length=255, blank=True)
    metadata = models.JSONField("metadata", default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "log audit keamanan"
        verbose_name_plural = "log audit keamanan"

    def __str__(self):
        return f"{self.get_event_type_display()} — {self.email or self.user} ({self.created_at:%Y-%m-%d %H:%M})"
