"""Halaman publik & autentikasi: beranda, masuk, keluar, registrasi, verifikasi OTP."""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from accounts.models import OTPPurpose, Role, SecurityEvent
from accounts.serializers import RegisterSerializer
from accounts.services import (
    GENERIC_OTP_ERROR,
    OTPCooldownError,
    OTPError,
    find_user_by_identifier,
    issue_otp_challenge,
    log_security_event,
    send_otp_email,
    verify_otp,
)
from galleries.models import GalleryAlbum
from packages.models import ServicePackage
from services.models import Service, ServiceCategory

from .helpers import home_for, is_safe_next


# --------------------------------------------------------------------- #
# Beranda
# --------------------------------------------------------------------- #

def home(request):
    """Landing page dinamis: katalog ringkas + statistik dari database."""
    services = Service.objects.filter(is_active=True).select_related('category')[:6]
    packages = ServicePackage.objects.filter(is_active=True)[:3]
    albums = GalleryAlbum.objects.filter(is_published=True)[:4]

    context = {
        'page_title': 'Layanan Kesenian dan Kebudayaan dalam Satu Platform',
        'page_subtitle': (
            'WEB-BKMM mempermudah pelanggan melihat katalog layanan, memesan jasa '
            'kesenian, menyewa perlengkapan, dan memantau status pesanan secara daring.'
        ),
        'services': services,
        'packages': packages,
        'albums': albums,
        'stats': [
            {'icon': 'bi-journal-text', 'value': Service.objects.filter(is_active=True).count(),
             'label': 'Layanan aktif'},
            {'icon': 'bi-box-seam', 'value': ServicePackage.objects.filter(is_active=True).count(),
             'label': 'Paket tersedia'},
            {'icon': 'bi-people', 'value': ServiceCategory.objects.count(),
             'label': 'Kategori kesenian'},
            {'icon': 'bi-images', 'value': albums.count(), 'label': 'Album galeri'},
        ],
    }
    return render(request, 'home.html', context)


# --------------------------------------------------------------------- #
# Masuk / keluar
# --------------------------------------------------------------------- #

@require_http_methods(['GET', 'POST'])
def login_page(request):
    if request.user.is_authenticated:
        return redirect(home_for(request.user))

    if request.method == 'POST':
        identifier = request.POST.get('username_or_email', '').strip()
        password = request.POST.get('password', '')

        if not identifier or not password:
            messages.error(request, 'Username/email dan password wajib diisi.')
        else:
            candidate = find_user_by_identifier(identifier)
            user = None
            if candidate is not None:
                user = authenticate(request, username=candidate.username, password=password)

            if user is None:
                log_security_event(SecurityEvent.LOGIN_FAILED, request=request,
                                   email=identifier)
                messages.error(request, 'Username/email atau password salah.')
            elif not user.is_active:
                messages.error(request, 'Akun tidak aktif. Silakan verifikasi email terlebih dahulu.')
            else:
                login(request, user)
                log_security_event(SecurityEvent.LOGIN_SUCCEEDED, request=request, user=user)
                messages.success(request, f'Selamat datang, {user.get_full_name() or user.username}!')
                next_url = request.GET.get('next', '')
                if is_safe_next(next_url):
                    return redirect(next_url)
                return redirect(home_for(user))

    return render(request, 'auth/login.html', {
        'page_title': 'Masuk',
        'page_subtitle': 'Gunakan akun pelanggan atau PIC kampus Anda.',
        'next': request.GET.get('next', ''),
    })


def logout_page(request):
    if request.user.is_authenticated:
        log_security_event(SecurityEvent.LOGOUT, request=request, user=request.user)
        logout(request)
        messages.info(request, 'Anda telah keluar dari akun.')
    return redirect('pages:home')


# --------------------------------------------------------------------- #
# Registrasi + verifikasi OTP email
# --------------------------------------------------------------------- #

@require_http_methods(['GET', 'POST'])
def register_page(request):
    if request.user.is_authenticated:
        return redirect(home_for(request.user))

    form_errors = {}
    form_values = {}
    form_global = None

    if request.method == 'POST':
        form_values = {key: request.POST.get(key, '').strip()
                       for key in RegisterSerializer.Meta.fields}
        form_values['role'] = request.POST.get('role', Role.CLIENT)
        serializer = RegisterSerializer(data=form_values)

        if serializer.is_valid():
            user = serializer.save()  # akun nonaktif sampai OTP diverifikasi
            code = None
            try:
                _challenge, code = issue_otp_challenge(user, OTPPurpose.REGISTRATION)
                send_otp_email(user, OTPPurpose.REGISTRATION, code)
            except OTPCooldownError as exc:
                messages.warning(request, str(exc))
            except Exception:  # noqa: BLE001 — SMTP gagal: user bisa minta kirim ulang
                messages.warning(
                    request,
                    'Akun berhasil dibuat tetapi email OTP gagal dikirim. '
                    'Gunakan tombol kirim ulang di halaman verifikasi.',
                )

            request.session['pending_verify_user'] = user.pk
            # Development: email ditampilkan di console, jadi tampilkan juga di layar.
            if code and settings.DEBUG and 'console' in settings.EMAIL_BACKEND:
                messages.warning(request, f'[DEV] Kode OTP untuk {user.email}: {code}')
            else:
                messages.info(
                    request,
                    'Registrasi berhasil. Kode OTP verifikasi telah dikirim ke email Anda.',
                )
            return redirect('pages:verify')
        form_errors = serializer.errors
        form_global = serializer.errors.get('__all__')

    return render(request, 'auth/register.html', {
        'page_title': 'Daftar Akun',
        'page_subtitle': 'Registrasi hanya tersedia untuk pelanggan dan PIC kampus.',
        'form_errors': form_errors,
        'form_global': form_global,
        'form_values': form_values,
        'role_choices': [(Role.CLIENT, 'Pelanggan'), (Role.PIC_KAMPUS, 'PIC Kampus')],
    })


@require_http_methods(['GET', 'POST'])
def verify_page(request):
    user_pk = request.session.get('pending_verify_user')
    user = None
    if user_pk:
        from accounts.models import User
        user = User.objects.filter(pk=user_pk).first()

    if user is None:
        messages.info(request, 'Tidak ada proses registrasi yang menunggu verifikasi.')
        return redirect('pages:register')

    if request.method == 'POST':
        if request.POST.get('action') == 'resend':
            code = None
            try:
                _challenge, code = issue_otp_challenge(user, OTPPurpose.REGISTRATION)
                send_otp_email(user, OTPPurpose.REGISTRATION, code)
                if code and settings.DEBUG and 'console' in settings.EMAIL_BACKEND:
                    messages.warning(request, f'[DEV] Kode OTP baru untuk {user.email}: {code}')
                else:
                    messages.info(request, 'Kode OTP baru telah dikirim ke email Anda.')
            except OTPCooldownError as exc:
                messages.warning(request, str(exc))
            except Exception:  # noqa: BLE001
                messages.error(request, 'Email OTP gagal dikirim. Coba lagi nanti.')
            return redirect('pages:verify')

        otp = request.POST.get('otp', '').strip()
        if not otp:
            messages.error(request, 'Masukkan kode OTP yang diterima lewat email.')
        else:
            try:
                verify_otp(user, OTPPurpose.REGISTRATION, otp)
            except OTPError:
                messages.error(request, GENERIC_OTP_ERROR)
            else:
                user.is_active = True
                user.save(update_fields=['is_active'])
                log_security_event(SecurityEvent.REGISTRATION_VERIFIED,
                                   request=request, user=user)
                request.session.pop('pending_verify_user', None)
                login(request, user)
                messages.success(request, 'Email berhasil diverifikasi. Akun Anda sudah aktif.')
                return redirect(home_for(user))

    return render(request, 'auth/verify.html', {
        'page_title': 'Verifikasi Email',
        'page_subtitle': f'Kode OTP 6 digit dikirim ke {user.email}.',
        'email': user.email,
        'username': user.username,
    })
