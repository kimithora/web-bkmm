"""Dekorator akses halaman: pelanggan (login) dan staf (admin level)."""

from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

from accounts.models import Role


def _next_param(request):
    """Path tujuan setelah login (aman dari open redirect)."""
    path = request.get_full_path()
    return f'?next={path}' if path else ''


def _to_login(request):
    """URL halaman masuk lengkap dengan parameter ``next``."""
    return reverse('pages:login') + _next_param(request)


def login_required_page(view):
    """Wajib login; bila belum, lempar ke halaman masuk."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(_to_login(request))
        return view(request, *args, **kwargs)

    return wrapper


def customer_page(view):
    """Khusus pelanggan/PIC kampus — staf dialihkan ke panel kelola."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(_to_login(request))
        if request.user.role in (Role.SUPERADMIN, Role.ADMIN_BKMM):
            messages.info(request, 'Anda login sebagai staf. Panel kelola ada di menu Kelola.')
            return redirect('pages:kelola_dashboard')
        return view(request, *args, **kwargs)

    return wrapper


def pic_kampus_page(view):
    """Khusus PIC kampus — staf ke panel kelola, client biasa ditolak.

    Dipakai halaman yang hanya boleh diakses PIC kampus (mis. peminjaman
    antar kampus). Client biasa dialihkan ke pesanan mereka dengan pesan.
    """

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(_to_login(request))
        if request.user.role in (Role.SUPERADMIN, Role.ADMIN_BKMM):
            messages.info(request, 'Anda login sebagai staf. Panel kelola ada di menu Kelola.')
            return redirect('pages:kelola_dashboard')
        if not request.user.is_pic_kampus:
            messages.error(
                request,
                'Peminjaman antar kampus hanya tersedia untuk akun PIC kampus.',
            )
            return redirect('pages:order_list')
        return view(request, *args, **kwargs)

    return wrapper


def staff_required_page(view):
    """Khusus superadmin & admin BKMM."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(_to_login(request))
        if request.user.role not in (Role.SUPERADMIN, Role.ADMIN_BKMM):
            messages.error(request, 'Halaman tersebut hanya untuk staf BKMM.')
            return redirect('pages:catalog')
        return view(request, *args, **kwargs)

    return wrapper


def superadmin_required_page(view):
    """Khusus superadmin (mis. pembuatan akun staf)."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(_to_login(request))
        if request.user.role != Role.SUPERADMIN:
            messages.error(request, 'Hanya superadmin yang dapat melakukan aksi ini.')
            return redirect('pages:kelola_dashboard')
        return view(request, *args, **kwargs)

    return wrapper
