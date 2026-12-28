"""Business logic aplikasi accounts, termasuk autentikasi OTP email.

Keamanan OTP:
- Kode 6 digit dihasilkan dengan ``secrets`` dan hanya disimpan sebagai
  digest HMAC-SHA256 (kunci ``SECRET_KEY``, terikat user + tujuan).
- Berlaku 5 menit, maksimal 5 percobaan salah, sekali pakai.
- Pengiriman ulang berjeda minimal 60 detik per akun per tujuan.
- Kode asli hanya ada di email yang dikirim — tidak pernah di DB/log.
"""

import hashlib
import hmac
import ipaddress
import math
import secrets

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import EmailMultiAlternatives, send_mail
from django.db import transaction
from django.utils import timezone

from .models import EmailOTPChallenge, Role, SecurityAuditLog, UserProfile

User = get_user_model()

# Role yang boleh dipilih sendiri oleh publik lewat endpoint register.
PUBLIC_REGISTRATION_ROLES = (Role.CLIENT, Role.PIC_KAMPUS)

# --- Kebijakan OTP ---------------------------------------------------
OTP_TTL_MINUTES = 5
OTP_MAX_ATTEMPTS = 5
OTP_RESEND_COOLDOWN_SECONDS = 60
RESET_TOKEN_TTL_MINUTES = 10
GENERIC_OTP_ERROR = "Kode OTP salah, kedaluwarsa, atau sudah digunakan."


class OTPError(ValueError):
    """Kode/token OTP tidak valid (pesan sengaja generik)."""


class OTPCooldownError(OTPError):
    def __init__(self, retry_after_seconds):
        super().__init__(
            f"Mohon tunggu {retry_after_seconds} detik sebelum meminta OTP baru."
        )
        self.retry_after_seconds = retry_after_seconds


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


def find_user_by_email(email):
    return User.objects.filter(email__iexact=(email or "").strip()).first()


# --- Audit log ---------------------------------------------------------

def _client_ip(request):
    if request is None:
        return None
    raw = request.META.get("REMOTE_ADDR", "")
    try:
        return str(ipaddress.ip_address(raw))
    except ValueError:
        return None


def log_security_event(event_type, *, request=None, user=None, email="", metadata=None):
    """Catat aktivitas keamanan. Kegagalan pencatatan tidak boleh menggagalkan auth."""
    try:
        if user is None and request is not None and getattr(request, "user", None) is not None:
            if request.user.is_authenticated:
                user = request.user
        SecurityAuditLog.objects.create(
            user=user,
            event_type=event_type,
            email=(email or (user.email if user else "")).lower()[:254],
            ip_address=_client_ip(request),
            user_agent=(request.META.get("HTTP_USER_AGENT", "") if request else "")[:255],
            metadata=metadata or {},
        )
    except Exception:  # noqa: BLE001 — audit tidak boleh menjadi titik gagal
        pass


# --- OTP: generate, hash, issue, verify --------------------------------

def _hash_otp(user_id, purpose, code):
    msg = f"bkmm-otp:{user_id}:{purpose}:{code}".encode()
    return hmac.new(settings.SECRET_KEY.encode(), msg, hashlib.sha256).hexdigest()


def _hash_reset_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def _generate_otp_code():
    return f"{secrets.randbelow(1_000_000):06d}"


@transaction.atomic
def issue_otp_challenge(user, purpose):
    """Terbitkan OTP baru untuk user+tujuan.

    Tantangan lama yang belum terpakai untuk tujuan yang sama dinonaktifkan.
    Melempar :class:`OTPCooldownError` bila permintaan terakhir < 60 detik.
    Mengembalikan ``(challenge, kode_asli)`` — kode asli hanya untuk email.
    """
    # Kunci baris user agar dua request bersamaan tidak lolos cooldown.
    User.objects.select_for_update().get(pk=user.pk)
    now = timezone.now()

    latest = (
        EmailOTPChallenge.objects.filter(user=user, purpose=purpose)
        .order_by("-created_at")
        .first()
    )
    if latest is not None:
        elapsed = (now - latest.created_at).total_seconds()
        if elapsed < OTP_RESEND_COOLDOWN_SECONDS:
            raise OTPCooldownError(math.ceil(OTP_RESEND_COOLDOWN_SECONDS - elapsed))

    EmailOTPChallenge.objects.filter(
        user=user, purpose=purpose, consumed_at__isnull=True
    ).update(consumed_at=now)

    from datetime import timedelta

    code = _generate_otp_code()
    challenge = EmailOTPChallenge.objects.create(
        user=user,
        purpose=purpose,
        code_digest=_hash_otp(user.pk, purpose, code),
        expires_at=now + timedelta(minutes=OTP_TTL_MINUTES),
    )
    return challenge, code


def send_otp_email(user, purpose, code):
    """Kirim OTP ke email user. Kode asli hanya muncul di email ini."""
    if purpose == "registration":
        subject = "Kode Verifikasi OTP LAREH"
        intro = (
            "Untuk melanjutkan proses verifikasi akun Anda, silakan gunakan "
            "kode One-Time Password (OTP) berikut:"
        )
    else:
        subject = "Kode Reset Password LAREH"
        intro = (
            "Untuk melanjutkan proses pengaturan ulang password Anda, silakan "
            "gunakan kode One-Time Password (OTP) berikut:"
        )
    body = (
        "Yth. Pengguna LAREH,\n\n"
        "Terima kasih telah menggunakan layanan "
        "LAREH - Rantak Alam Wedding Organizer.\n\n"
        f"{intro}\n\n"
        f"    {code}\n\n"
        f"Kode OTP ini berlaku selama {OTP_TTL_MINUTES} menit sejak email diterima.\n"
        "\n"
        "Penting untuk diperhatikan:\n"
        "- Jangan membagikan kode OTP kepada siapa pun.\n"
        "- Tim LAREH tidak pernah meminta kode OTP melalui telepon maupun pesan pribadi.\n"
        "- Apabila Anda tidak merasa melakukan permintaan verifikasi, abaikan email ini.\n"
        "\n"
        "Terima kasih telah mempercayakan kebutuhan layanan Anda kepada LAREH.\n"
        "\n"
        "Hormat kami,\n"
        "\n"
        "Tim LAREH\n"
        "Rantak Alam\n"
        "BKMM\n"
    )

    html_body = f"""<!DOCTYPE html>
<html lang="id">
  <body style="margin:0;padding:0;background:#f4f5f7;font-family:Arial,Helvetica,sans-serif;color:#1f2937;">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f5f7;padding:24px 12px;">
      <tr>
        <td align="center">
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#ffffff;border-radius:12px;overflow:hidden;border:1px solid #e5e7eb;">
            <tr>
              <td style="background:#151b26;padding:20px 28px;">
                <div style="font-size:22px;font-weight:700;letter-spacing:2px;color:#ffffff;">LAREH</div>
                <div style="font-size:12px;color:#d9a441;margin-top:4px;">Rantak Alam Wedding Organizer</div>
              </td>
            </tr>
            <tr>
              <td style="padding:28px;">
                <p style="margin:0 0 14px 0;font-size:15px;line-height:1.7;">Yth. Pengguna <strong>LAREH</strong>,</p>
                <p style="margin:0 0 14px 0;font-size:15px;line-height:1.7;">Terima kasih telah menggunakan layanan <strong>LAREH - Rantak Alam Wedding Organizer</strong>.</p>
                <p style="margin:0 0 18px 0;font-size:15px;line-height:1.7;">{intro}</p>

                <div style="margin:22px 0;text-align:center;">
                  <div style="display:inline-block;background:#fff8e7;border:2px solid #d9a441;border-radius:12px;padding:18px 28px;">
                    <div style="font-size:12px;letter-spacing:1px;color:#6b7280;margin-bottom:8px;text-transform:uppercase;">Kode OTP Anda</div>
                    <div style="font-size:36px;font-weight:800;letter-spacing:10px;color:#1f2937;line-height:1.2;">{code}</div>
                  </div>
                </div>

                <p style="margin:0 0 16px 0;font-size:14px;line-height:1.7;color:#4b5563;text-align:center;">
                  Kode OTP ini berlaku selama <strong>{OTP_TTL_MINUTES} menit</strong> sejak email diterima.
                </p>

                <div style="background:#f9fafb;border:1px solid #e5e7eb;border-radius:8px;padding:14px 16px;margin:18px 0;">
                  <p style="margin:0 0 8px 0;font-size:13px;font-weight:700;color:#1f2937;">Penting untuk diperhatikan:</p>
                  <ul style="margin:0;padding-left:18px;font-size:13px;line-height:1.7;color:#4b5563;">
                    <li>Jangan membagikan kode OTP kepada siapa pun.</li>
                    <li>Tim LAREH tidak pernah meminta kode OTP melalui telepon maupun pesan pribadi.</li>
                    <li>Apabila Anda tidak merasa melakukan permintaan verifikasi, abaikan email ini.</li>
                  </ul>
                </div>

                <p style="margin:18px 0 0 0;font-size:14px;line-height:1.7;color:#4b5563;">Terima kasih telah mempercayakan kebutuhan layanan Anda kepada LAREH.</p>
              </td>
            </tr>
            <tr>
              <td style="padding:18px 28px;background:#f9fafb;border-top:1px solid #e5e7eb;">
                <p style="margin:0;font-size:13px;line-height:1.7;color:#6b7280;">
                  Hormat kami,<br>
                  <strong style="color:#1f2937;">Tim LAREH</strong><br>
                  Rantak Alam<br>
                  BKMM
                </p>
              </td>
            </tr>
          </table>
        </td>
      </tr>
    </table>
  </body>
</html>"""

    message = EmailMultiAlternatives(
        subject,
        body,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
    )
    message.attach_alternative(html_body, "text/html")
    message.send(fail_silently=False)


def verify_otp(user, purpose, code):
    """Verifikasi kode terhadap tantangan aktif terakhir.

    Berhasil → challenge dikonsumsi dan dikembalikan.
    Gagal → percobaan dicatat; pada percobaan ke-5 challenge dikunci.
    Semua kegagalan menghasilkan pesan generik yang sama.

    Perubahan state (attempts/consumed_at) di-commit di dalam transaksi
    SEBELUM error dilempar — kalau tidak, rollback transaksi akan
    menghapus catatan percobaan gagal.
    """
    verified_challenge = None
    with transaction.atomic():
        challenge = (
            EmailOTPChallenge.objects.filter(user=user, purpose=purpose, consumed_at__isnull=True)
            .select_for_update()
            .order_by("-created_at")
            .first()
        )
        if challenge is not None:
            now = timezone.now()
            if challenge.is_expired or challenge.attempts >= OTP_MAX_ATTEMPTS:
                challenge.consumed_at = now
                challenge.save(update_fields=["consumed_at"])
            elif not hmac.compare_digest(
                _hash_otp(user.pk, purpose, (code or "").strip()), challenge.code_digest
            ):
                challenge.attempts += 1
                fields = ["attempts"]
                if challenge.attempts >= OTP_MAX_ATTEMPTS:
                    challenge.consumed_at = now
                    fields.append("consumed_at")
                challenge.save(update_fields=fields)
            else:
                challenge.consumed_at = now
                challenge.save(update_fields=["consumed_at"])
                verified_challenge = challenge

    if verified_challenge is None:
        raise OTPError(GENERIC_OTP_ERROR)
    return verified_challenge


def issue_password_reset_token(challenge):
    """Setelah OTP reset benar: terbitkan token reset sekali pakai (plaintext hanya di respons)."""
    from datetime import timedelta

    token = secrets.token_urlsafe(32)
    challenge.reset_token_digest = _hash_reset_token(token)
    challenge.reset_expires_at = timezone.now() + timedelta(minutes=RESET_TOKEN_TTL_MINUTES)
    challenge.save(update_fields=["reset_token_digest", "reset_expires_at"])
    return token


@transaction.atomic
def confirm_password_reset(reset_token, new_password):
    """Tukar token reset dengan password baru; cabut semua sesi/token lama user."""
    from rest_framework.authtoken.models import Token

    challenge = (
        EmailOTPChallenge.objects.filter(reset_token_digest=_hash_reset_token(reset_token or ""))
        .select_for_update()
        .first()
    )
    now = timezone.now()
    if (
        challenge is None
        or not challenge.reset_expires_at
        or now > challenge.reset_expires_at
        or not challenge.user.is_active
    ):
        raise OTPError("Token reset tidak valid atau sudah kedaluwarsa.")

    user = challenge.user
    try:
        validate_password(new_password, user=user)
    except DjangoValidationError:
        raise  # dibiarkan ke pemanggil; token belum dikonsumsi

    user.set_password(new_password)
    user.save()

    # Token sekali pakai: bersihkan grant dan nonaktifkan OTP reset lain milik user.
    challenge.reset_token_digest = ""
    challenge.reset_expires_at = None
    challenge.save(update_fields=["reset_token_digest", "reset_expires_at"])
    EmailOTPChallenge.objects.filter(
        user=user, purpose="password_reset", consumed_at__isnull=True
    ).update(consumed_at=now)
    Token.objects.filter(user=user).delete()
    return user
