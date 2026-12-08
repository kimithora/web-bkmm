"""Business logic aplikasi accounts."""

from django.contrib.auth import get_user_model
from django.db import transaction

from .models import Role, UserProfile

User = get_user_model()

# Role yang boleh dipilih sendiri oleh publik lewat endpoint register.
PUBLIC_REGISTRATION_ROLES = (Role.CLIENT, Role.PIC_KAMPUS)


@transaction.atomic
def create_user_account(*, profile_data=None, **user_data):
    """Buat user + lengkapi profilnya dalam satu transaksi.
    Field profil (phone, address, birth_date, campus_name) dipisahkan
    dari ``user_data`` lalu ditulis ke ``UserProfile``.
    """
    profile_data = profile_data or {}
    password = user_data.pop("password", None)
    user = User(**user_data)
    if password:
        user.set_password(password)
    user.save()
    profile, _ = UserProfile.objects.get_or_create(user=user)
    for field in ("phone", "address", "birth_date", "campus_name"):
        if field in profile_data:
            setattr(profile, field, profile_data[field])
    profile.save()
    user.profile = profile  # perbarui cache OneToOne yang dibuat signal (instance lama kosong)
    return user


def find_user_by_identifier(identifier):
    """Cari user berdasarkan username, lalu email (tidak case-sensitive)."""
    user = User.objects.filter(username=identifier).first()
    if user is None:
        user = User.objects.filter(email__iexact=identifier).first()
    return user
