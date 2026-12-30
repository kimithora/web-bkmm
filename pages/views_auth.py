"""Halaman publik & autentikasi: beranda, masuk, keluar, registrasi, verifikasi OTP, syarat & ketentuan."""

from pathlib import Path

import markdown as md
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from accounts.models import OTPPurpose, Role, SecurityEvent, User
from accounts.serializers import RegisterSerializer
from accounts.services import (
    GENERIC_OTP_ERROR,
    OTPCooldownError,
    OTPError,
    confirm_password_reset,
    find_user_by_email,
    find_user_by_identifier,
    issue_otp_challenge,
    issue_password_reset_token,
    log_security_event,
    send_otp_email,
    verify_otp,
)
from django.core.exceptions import ValidationError as DjangoValidationError
from galleries.models import GalleryAlbum
from packages.models import ServicePackage
from services.models import Service, ServiceCategory

from .helpers import home_for, is_safe_next


def _email_unconfigured():
    """True bila email OTP tidak akan benar-benar sampai ke inbox.

    Berlaku untuk backend console (hanya cetak ke log) maupun SMTP yang
    kredensialnya belum diisi. Pada kondisi ini kode OTP ditampilkan di layar
    agar pengguna tetap bisa menyelesaikan registrasi/verifikasi.
    """
    if 'console' in settings.EMAIL_BACKEND:
        return True
    if settings.EMAIL_BACKEND.endswith('smtp.EmailBackend'):
        return not (settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD)
    return False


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
        # Nilai form untuk diisi ulang saat validasi gagal (kecuali berkas, yang
        # tidak dapat diisi ulang browser setelah memuat ulang halaman).
        form_values = {
            key: request.POST.get(key, '').strip()
            for key in RegisterSerializer.Meta.fields
            if key != 'rekomendasi_pdf'
        }
        form_values['role'] = request.POST.get('role', Role.CLIENT)
        # DateField DRF menolak string kosong ('') — kirim None (allow_null=True).
        if not form_values.get('birth_date'):
            form_values['birth_date'] = None

        # Gabungkan POST dan berkas berupa undangan (FILES) ke dalam satu data
        # agar FileField (mis. rekomendasi_pdf) terbaca oleh serializer. Hanya
        # sertakan rekomendasi_pdf bila benar-benar diunggah.
        data = dict(form_values)
        for key, uploaded in request.FILES.items():
            data[key] = uploaded
        serializer = RegisterSerializer(data=data)

        if serializer.is_valid():
            user = serializer.save()  # akun nonaktif sampai OTP diverifikasi
            code = None
            send_failed = False
            try:
                _challenge, code = issue_otp_challenge(user, OTPPurpose.REGISTRATION)
                send_otp_email(user, OTPPurpose.REGISTRATION, code)
            except OTPCooldownError as exc:
                code = None
                messages.warning(request, str(exc))
            except Exception:  # noqa: BLE001 — SMTP gagal: user bisa minta kirim ulang
                send_failed = True

            request.session['pending_verify_user'] = user.pk
            # Email backend console (atau SMTP tanpa kredensial) berarti email
            # TIDAK benar-benar terkirim — tampilkan kodenya di layar agar
            # registrasi tetap bisa diselesaikan.
            if code and _email_unconfigured():
                messages.warning(request, f'[DEV] Kode OTP untuk {user.email}: {code}')
            elif send_failed:
                messages.warning(
                    request,
                    'Akun berhasil dibuat tetapi email OTP gagal dikirim. '
                    'Gunakan tombol kirim ulang di halaman verifikasi.',
                )
            elif code:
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
            send_failed = False
            try:
                _challenge, code = issue_otp_challenge(user, OTPPurpose.REGISTRATION)
                send_otp_email(user, OTPPurpose.REGISTRATION, code)
            except OTPCooldownError as exc:
                code = None
                messages.warning(request, str(exc))
            except Exception:  # noqa: BLE001
                send_failed = True

            if code and _email_unconfigured():
                messages.warning(request, f'[DEV] Kode OTP baru untuk {user.email}: {code}')
            elif send_failed:
                messages.error(request, 'Email OTP gagal dikirim. Coba lagi nanti.')
            elif code:
                messages.info(request, 'Kode OTP baru telah dikirim ke email Anda.')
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
                request.session.pop('pending_verify_user', None)
                if user.role == Role.PIC_KAMPUS:
                    # PIC kampus belum bisa login: menunggu persetujuan admin/superadmin.
                    log_security_event(
                        SecurityEvent.OTP_VERIFIED,
                        request=request, user=user,
                        metadata={"purpose": OTPPurpose.REGISTRATION, "stage": "pending_approval"},
                    )
                    messages.info(
                        request,
                        'Email berhasil diverifikasi. Akun PIC kampus Anda masih menunggu '
                        'persetujuan admin BKMM sebelum dapat login. Berkas rekomendasi kampus '
                        'telah diserahkan kepada admin untuk ditinjau.',
                    )
                    return redirect('pages:login')
                user.is_active = True
                user.save(update_fields=['is_active'])
                log_security_event(
                    SecurityEvent.OTP_VERIFIED,
                    request=request, user=user,
                    metadata={"purpose": OTPPurpose.REGISTRATION},
                )
                log_security_event(
                    SecurityEvent.REGISTRATION_VERIFIED, request=request, user=user, email=user.email
                )
                login(request, user)
                messages.success(request, 'Email berhasil diverifikasi. Akun Anda sudah aktif.')
                return redirect(home_for(user))

    return render(request, 'auth/verify.html', {
        'page_title': 'Verifikasi Email',
        'page_subtitle': f'Kode OTP 6 digit dikirim ke {user.email}.',
        'email': user.email,
        'username': user.username,
    })


# --------------------------------------------------------------------- #
# Syarat dan Ketentuan Layanan
# --------------------------------------------------------------------- #

@require_http_methods(['GET'])
def terms_page(request):
    """Halaman Syarat dan Ketentuan Layanan.

    Isi halaman diambil berkas 'Terms and Conditions.md' di root proyek
    lalu dirender menjadi HTML agar dapat ditampilkan di browser.
    """
    md_path = Path(settings.BASE_DIR) / 'Terms and Conditions.md'
    if not md_path.exists():
        raise Http404('Berkas syarat dan ketentuan tidak tersedia.')

    raw = md_path.read_text(encoding='utf-8')
    terms_html = md.markdown(raw, extensions=['tables', 'fenced_code'])

    return render(request, 'pages/terms.html', {
        'page_title': 'Syarat dan Ketentuan — Lareh',
        'page_subtitle': 'Ketentuan penggunaan layanan Lareh yang wajib disetujui saat mendaftar.',
        'terms_html': terms_html,
    })

# --------------------------------------------------------------------- #
# Halaman Developer (tim pengembang LAREH)
# --------------------------------------------------------------------- #

# Data tim pengembang LAREH. Bersifat statis (tanpa database) agar halaman
# ini tetap dapat ditampilkan tanpa perubahan skema apa pun. 'photo' menunjuk
# berkas placeholder di static/img/developers/ — ganti dengan foto asli bila
# tersedia (cukup timpa berkasnya, tidak perlu mengubah template).
DEVELOPER_TEAM = [
    {
        'slug': 'kimi-thora-refolino',
        'name': 'Kimi Thora Refolino',
        'initials': 'KR',
        'primary_role': 'Project Leader',
        'roles': ['Project Leader', 'BackEnd Developer'],
        'accent': '#8F1D2C',
        'photo': 'img/developers/kimi-thora-refolino.svg',
        'description': (
            'Bertanggung jawab dalam memimpin dan mengoordinasikan keseluruhan '
            'proses pengembangan proyek LAREH, merancang arsitektur sistem, '
            'mengembangkan logika backend, mengelola database, serta memastikan '
            'integrasi dan fungsionalitas sistem berjalan sesuai kebutuhan.'
        ),
    },
    {
        'slug': 'olivia-apriyani',
        'name': 'Olivia Apriyani',
        'initials': 'OA',
        'primary_role': 'UI/UX Designer',
        'roles': ['UI/UX Designer', 'FrontEnd Developer'],
        'accent': '#C5A15A',
        'photo': 'img/developers/olivia-apriyani.svg',
        'description': (
            'Bertanggung jawab dalam merancang pengalaman dan antarmuka pengguna '
            '(UI/UX), mengembangkan tampilan frontend, memastikan konsistensi '
            'desain visual, serta menciptakan pengalaman penggunaan website yang '
            'intuitif, responsif, dan mudah dipahami.'
        ),
    },
    {
        'slug': 'adriana-bernadeta-rahakbawu',
        'name': 'Adriana Bernadeta Rahakbawu',
        'initials': 'AR',
        'primary_role': 'Quality Assurance (QA)',
        'roles': ['Quality Assurance (QA)', 'System Engineer'],
        'accent': '#5B1420',
        'photo': 'img/developers/adriana-bernadeta-rahakbawu.svg',
        'description': (
            'Bertanggung jawab dalam melakukan pengujian dan evaluasi kualitas '
            'sistem, mengidentifikasi bug dan potensi kesalahan, memastikan '
            'setiap fitur berjalan sesuai kebutuhan, serta mendukung perancangan '
            'dan pengelolaan infrastruktur sistem.'
        ),
    },
]

# Pembagian kontribusi tim berdasarkan bidang pekerjaan.
DEVELOPER_CONTRIBUTIONS = [
    {
        'icon': 'bi-diagram-3',
        'title': 'Project Management & Backend Development',
        'owner': 'Kimi Thora Refolino',
        'items': [
            'Memimpin dan mengoordinasikan proses pengembangan LAREH',
            'Merancang arsitektur sistem serta logika backend',
            'Mengelola basis data dan integrasi antar modul',
            'Memastikan fungsionalitas sistem sesuai kebutuhan',
        ],
    },
    {
        'icon': 'bi-pen-angle',
        'title': 'UI/UX Design & Frontend Development',
        'owner': 'Olivia Apriyani',
        'items': [
            'Merancang pengalaman dan antarmuka pengguna (UI/UX)',
            'Mengembangkan tampilan frontend halaman LAREH',
            'Menjaga konsistensi identitas visual website',
            'Menciptakan pengalaman intuitif dan responsif',
        ],
    },
    {
        'icon': 'bi-clipboard-check',
        'title': 'Quality Assurance & System Engineering',
        'owner': 'Adriana Bernadeta Rahakbawu',
        'items': [
            'Menguji dan mengevaluasi kualitas sistem',
            'Mengidentifikasi bug dan potensi kesalahan',
            'Memastikan setiap fitur berjalan sesuai kebutuhan',
            'Mendukung perancangan infrastruktur sistem',
        ],
    },
]


@require_http_methods(['GET'])
def developer_page(request):
    """Halaman informasi tim pengembang LAREH (konten statis, tanpa database)."""
    return render(request, 'pages/developer.html', {
        'page_title': 'Developer',
        'page_subtitle': 'Kenali tim di balik pengembangan sistem informasi LAREH.',
        'team_members': DEVELOPER_TEAM,
        'contributions': DEVELOPER_CONTRIBUTIONS,
    })


# --------------------------------------------------------------------- #
# Lupa kata sandi (OTP email + reset password)
# --------------------------------------------------------------------- #

@require_http_methods(['GET', 'POST'])
def forgot_password_page(request):
    if request.user.is_authenticated:
        return redirect(home_for(request.user))

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        if not email:
            messages.error(request, 'Email wajib diisi.')
            return redirect('pages:forgot_password')

        user = find_user_by_email(email)
        if user is not None and user.is_active:
            code = None
            try:
                _challenge, code = issue_otp_challenge(user, OTPPurpose.PASSWORD_RESET)
                send_otp_email(user, OTPPurpose.PASSWORD_RESET, code)
                log_security_event(
                    SecurityEvent.OTP_REQUESTED,
                    request=request, user=user, email=email,
                    metadata={'purpose': OTPPurpose.PASSWORD_RESET},
                )
            except OTPCooldownError as exc:
                messages.warning(request, str(exc))
                request.session['pending_password_reset_user'] = user.pk
                return redirect('pages:forgot_password_verify')
            except Exception:
                messages.error(request, 'Gagal mengirim email OTP. Coba lagi beberapa saat lagi.')
                return redirect('pages:forgot_password')

            request.session['pending_password_reset_user'] = user.pk
            request.session.pop('password_reset_token', None)
            if code and _email_unconfigured():
                messages.warning(request, f'[DEV] Kode OTP reset password untuk {user.email}: {code}')
            else:
                messages.info(request, 'Jika email terdaftar, kode OTP reset password telah dikirim.')
            return redirect('pages:forgot_password_verify')

        # Respons generik agar tidak membocorkan apakah email terdaftar.
        messages.info(request, 'Jika email terdaftar, kode OTP reset password telah dikirim.')
        return redirect('pages:forgot_password')

    return render(request, 'auth/forgot_password.html', {
        'page_title': 'Lupa Kata Sandi',
        'page_subtitle': 'Masukkan email akun Anda untuk menerima kode OTP reset password.',
    })


@require_http_methods(['GET', 'POST'])
def forgot_password_verify_page(request):
    if request.user.is_authenticated:
        return redirect(home_for(request.user))

    user_pk = request.session.get('pending_password_reset_user')
    user = User.objects.filter(pk=user_pk).first() if user_pk else None
    if user is None:
        messages.info(request, 'Mulai dari permintaan lupa kata sandi terlebih dahulu.')
        return redirect('pages:forgot_password')

    if request.method == 'POST':
        if request.POST.get('action') == 'resend':
            code = None
            try:
                _challenge, code = issue_otp_challenge(user, OTPPurpose.PASSWORD_RESET)
                send_otp_email(user, OTPPurpose.PASSWORD_RESET, code)
            except OTPCooldownError as exc:
                messages.warning(request, str(exc))
                return redirect('pages:forgot_password_verify')
            except Exception:
                messages.error(request, 'Gagal mengirim email OTP. Coba lagi nanti.')
                return redirect('pages:forgot_password_verify')

            if code and _email_unconfigured():
                messages.warning(request, f'[DEV] Kode OTP reset password baru untuk {user.email}: {code}')
            else:
                messages.info(request, 'Kode OTP baru telah dikirim ke email Anda.')
            return redirect('pages:forgot_password_verify')

        otp = request.POST.get('otp', '').strip()
        if not otp:
            messages.error(request, 'Masukkan kode OTP yang diterima lewat email.')
        else:
            try:
                challenge = verify_otp(user, OTPPurpose.PASSWORD_RESET, otp)
            except OTPError:
                log_security_event(
                    SecurityEvent.OTP_VERIFICATION_FAILED,
                    request=request, user=user, email=user.email,
                    metadata={'purpose': OTPPurpose.PASSWORD_RESET},
                )
                messages.error(request, GENERIC_OTP_ERROR)
            else:
                reset_token = issue_password_reset_token(challenge)
                request.session['password_reset_token'] = reset_token
                request.session['password_reset_user'] = user.pk
                log_security_event(
                    SecurityEvent.PASSWORD_RESET_OTP_VERIFIED,
                    request=request, user=user, email=user.email,
                )
                messages.success(request, 'Kode OTP benar. Silakan buat kata sandi baru.')
                return redirect('pages:forgot_password_reset')

    return render(request, 'auth/forgot_password_verify.html', {
        'page_title': 'Verifikasi OTP Reset Password',
        'page_subtitle': f'Masukkan kode OTP 6 digit yang dikirim ke {user.email}.',
        'email': user.email,
    })


@require_http_methods(['GET', 'POST'])
def forgot_password_reset_page(request):
    if request.user.is_authenticated:
        return redirect(home_for(request.user))

    reset_token = request.session.get('password_reset_token')
    user_pk = request.session.get('password_reset_user')
    user = User.objects.filter(pk=user_pk).first() if user_pk else None
    if not reset_token or user is None:
        messages.info(request, 'Sesi reset password tidak valid. Silakan ulangi proses lupa kata sandi.')
        return redirect('pages:forgot_password')

    if request.method == 'POST':
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not new_password or not confirm_password:
            messages.error(request, 'Kata sandi baru dan konfirmasi wajib diisi.')
        elif new_password != confirm_password:
            messages.error(request, 'Konfirmasi kata sandi tidak sama.')
        else:
            try:
                confirm_password_reset(reset_token, new_password)
            except DjangoValidationError as exc:
                for err in exc.messages:
                    messages.error(request, err)
            except OTPError as exc:
                messages.error(request, str(exc))
                return redirect('pages:forgot_password')
            else:
                request.session.pop('password_reset_token', None)
                request.session.pop('password_reset_user', None)
                request.session.pop('pending_password_reset_user', None)
                log_security_event(
                    SecurityEvent.PASSWORD_RESET_COMPLETED,
                    request=request, user=user, email=user.email,
                )
                messages.success(request, 'Kata sandi berhasil diubah. Silakan masuk dengan kata sandi baru.')
                return redirect('pages:login')

    return render(request, 'auth/forgot_password_reset.html', {
        'page_title': 'Buat Kata Sandi Baru',
        'page_subtitle': 'Masukkan kata sandi baru untuk akun Anda.',
        'email': user.email,
    })
