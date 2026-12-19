"""Utilitas halaman: tujuan setelah login dan pemeriksaan URL tujuan."""


def home_for(user):
    """Halaman tujuan setelah login sesuai role user."""
    if user is None or not user.is_authenticated:
        return 'pages:home'
    if user.role in ('superadmin', 'admin_bkmm'):
        return 'pages:kelola_dashboard'
    return 'pages:catalog'


def is_safe_next(url):
    """Hanya izinkan path lokal (mencegah open redirect ke domain lain)."""
    if not url:
        return False
    return url.startswith('/') and not url.startswith('//') and not url.startswith('/\\')
