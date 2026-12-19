"""Buat 4 akun demo lokal (satu per role) untuk pengembangan.

Jalankan:  python manage.py seed_demo_users

Peringatan: password di bawah hanya untuk development lokal. Jangan
dipakai di production — buat akun production lewat `createsuperuser`
dan endpoint manajemen user (khusus superadmin).
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Role, UserProfile

User = get_user_model()

DEMO_USERS = [
    {
        "username": "superadmin",
        "email": "superadmin@bkmm.local",
        "password": "SuperAdmin123!",
        "role": Role.SUPERADMIN,
        "first_name": "Super",
        "last_name": "Admin",
        "profile": {"phone": "081200000001"},
    },
    {
        "username": "adminbkmm",
        "email": "admin@bkmm.local",
        "password": "AdminBKMM123!",
        "role": Role.ADMIN_BKMM,
        "first_name": "Admin",
        "last_name": "BKMM",
        "profile": {"phone": "081200000002"},
    },
    {
        "username": "clientdemo",
        "email": "client@bkmm.local",
        "password": "Client12345!",
        "role": Role.CLIENT,
        "first_name": "Client",
        "last_name": "Demo",
        "profile": {"phone": "081200000003", "address": "Bandung"},
    },
    {
        "username": "picdemo",
        "email": "pic@bkmm.local",
        "password": "PicKampus123!",
        "role": Role.PIC_KAMPUS,
        "first_name": "PIC",
        "last_name": "Demo",
        "profile": {"phone": "081200000004", "campus_name": "Universitas Padjadjaran"},
    },
]


class Command(BaseCommand):
    help = "Buat akun demo lokal untuk keempat role (idempotent)."

    @transaction.atomic
    def handle(self, *args, **options):
        for spec in DEMO_USERS:
            profile_data = spec.pop("profile") if "profile" in spec else {}
            # __init__
            user, created = User.objects.get_or_create(
                username=spec["username"],
                defaults={
                    "email": spec["email"],
                    "role": spec["role"],
                    "first_name": spec["first_name"],
                    "last_name": spec["last_name"],
                },
            )
            if created:
                user.set_password(spec["password"])
                user.save()
                action = "dibuat"
            else:
                # Samakan role/email dengan spesifikasi, password tidak diubah.
                user.role = spec["role"]
                user.email = spec["email"]
                user.is_active = True
                user.save()  # penuh: flag staff/superuser ikut tersinkron dari role
                action = "sudah ada (diperbarui tanpa mengubah password)"
            profile, _ = UserProfile.objects.get_or_create(user=user)
            for field, value in profile_data.items():
                setattr(profile, field, value)
            profile.save()
            self.stdout.write(
                f"[{action}] {user.username} — role={user.role} "
                f"(is_staff={user.is_staff}, is_superuser={user.is_superuser})"
            )
            spec["profile"] = profile_data  # pulihkan untuk keperluan lain bila command diulang
        self.stdout.write(self.style.SUCCESS("Seed akun demo selesai."))
