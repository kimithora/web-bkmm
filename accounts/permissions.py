"""Permission DRF berbasis role untuk seluruh aplikasi.

Pakai di view sebagai contoh::

    permission_classes = [IsAdminLevel]

atau dinamis melalui ``get_permissions()``:

    if self.action in ("list", "retrieve") and SAFE_METHODS: AllowAny
    else: IsAdminLevel

Role yang tersedia: ``superadmin``, ``admin_bkmm``, ``client``, ``pic_kampus``.
"""

from rest_framework.permissions import BasePermission

from .models import Role


class HasRole(BasePermission):
    """Base permission: izinkan hanya user terautentikasi dengan role tertentu."""

    allowed_roles = ()

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role in self.allowed_roles)


class IsSuperAdmin(HasRole):
    allowed_roles = (Role.SUPERADMIN,)


class IsAdminBkmm(HasRole):
    allowed_roles = (Role.ADMIN_BKMM,)


class IsAdminLevel(HasRole):
    """Superadmin atau admin BKMM (staf pengelola sistem)."""

    allowed_roles = (Role.SUPERADMIN, Role.ADMIN_BKMM)


class IsClient(HasRole):
    allowed_roles = (Role.CLIENT,)


class IsPicKampus(HasRole):
    allowed_roles = (Role.PIC_KAMPUS,)


class IsCustomerLevel(HasRole):
    """Client atau PIC kampus (pengguna layanan)."""

    allowed_roles = (Role.CLIENT, Role.PIC_KAMPUS)
