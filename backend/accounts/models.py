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
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        if self.user_id and self.user.role == Role.PIC_KAMPUS and not self.campus_name.strip():
            raise ValidationError({"campus_name": "PIC kampus wajib mengisi nama kampus."})

    def __str__(self):
        return f"Profil {self.user.username}"
