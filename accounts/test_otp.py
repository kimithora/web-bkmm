"""Tests alur OTP email: registrasi terverifikasi & reset password.

Skenario kegagalan yang dicover: OTP salah, percobaan habis (maks. 5),
kedaluwarsa, cooldown kirim ulang 60 detik, replay OTP/token,
anti-enumeration pada lupa password, dan pencabutan token setelah reset.
"""

import re
from datetime import timedelta

from io import StringIO

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import EmailOTPChallenge, OTPPurpose, SecurityAuditLog, SecurityEvent

User = get_user_model()
STRONG = "KuatSekali123!"
NEW_STRONG = "BaruKuat456!"


def extract_otp(message):
    # Format baru: kode berdiri sendiri di baris tersendiri ("    123456");
    # format lama: "Kode OTP Anda: 123456".
    match = re.search(r"^\s*(\d{6})\s*$", message.body, re.MULTILINE)
    if not match:
        match = re.search(r"Kode OTP Anda:\s*(\d{6})", message.body)
    assert match, f"OTP tidak ditemukan di email: {message.body}"
    return match.group(1)


class RegistrationOTPTests(APITestCase):
    def setUp(self):
        mail.outbox = []
        resp = self.client.post(
            "/api/auth/register/",
            {
                "username": "sari", "email": "sari@x.local", "password": STRONG,
                "role": "client", "phone": "0812",
            },
            format="json",
        )
        assert resp.status_code == 201, resp.data
        self.user = User.objects.get(username="sari")

    def test_register_membuat_akun_nonaktif_dan_mengirim_otp(self):
        self.assertFalse(self.user.is_active)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["sari@x.local"])
        challenge = EmailOTPChallenge.objects.get(user=self.user)
        self.assertEqual(challenge.purpose, OTPPurpose.REGISTRATION)
        # OTP asli tidak disimpan plaintext.
        code = extract_otp(mail.outbox[0])
        self.assertNotEqual(challenge.code_digest, code)
        self.assertEqual(len(challenge.code_digest), 64)

    def test_login_sebelum_verifikasi_ditolak(self):
        resp = self.client.post(
            "/api/auth/login/",
            {"username_or_email": "sari@x.local", "password": STRONG},
            format="json",
        )
        self.assertIn(resp.status_code, (401, 403))

    def test_salah_lalu_benar_dan_replay_ditolak(self):
        code = extract_otp(mail.outbox[0])
        wrong = self.client.post(
            "/api/auth/verify-registration/",
            {"username_or_email": "sari@x.local", "otp": "000000" if code != "000000" else "111111"},
            format="json",
        )
        self.assertEqual(wrong.status_code, 400)
        self.assertFalse(User.objects.get(pk=self.user.pk).is_active)

        ok = self.client.post(
            "/api/auth/verify-registration/",
            {"username_or_email": "sari@x.local", "otp": code},
            format="json",
        )
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(User.objects.get(pk=self.user.pk).is_active)

        # OTP yang sama tidak bisa dipakai lagi.
        replay = self.client.post(
            "/api/auth/verify-registration/",
            {"username_or_email": "sari@x.local", "otp": code},
            format="json",
        )
        self.assertEqual(replay.status_code, 400)

    def test_maksimal_5_percobaan_salah_mengunci_otp(self):
        code = extract_otp(mail.outbox[0])
        wrong_code = "000000" if code != "000000" else "111111"
        for _ in range(5):
            resp = self.client.post(
                "/api/auth/verify-registration/",
                {"username_or_email": "sari@x.local", "otp": wrong_code},
                format="json",
            )
            self.assertEqual(resp.status_code, 400)
        # Kode yang benar pun kini ditolak karena tantangan terkunci.
        resp = self.client.post(
            "/api/auth/verify-registration/",
            {"username_or_email": "sari@x.local", "otp": code},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertFalse(User.objects.get(pk=self.user.pk).is_active)

    def test_otp_kedaluwarsa_ditolak(self):
        code = extract_otp(mail.outbox[0])
        EmailOTPChallenge.objects.filter(user=self.user).update(
            expires_at=timezone.now() - timedelta(minutes=1)
        )
        resp = self.client.post(
            "/api/auth/verify-registration/",
            {"username_or_email": "sari@x.local", "otp": code},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)

    def test_resend_cooldown_60_detik_lalu_berhasil(self):
        # Masih dalam masa cooldown.
        resp = self.client.post(
            "/api/auth/resend-registration-otp/", {"email": "sari@x.local"}, format="json"
        )
        self.assertEqual(resp.status_code, 429)

        # Mundurkan waktu tantangan terakhir melewati cooldown.
        EmailOTPChallenge.objects.filter(user=self.user).update(
            created_at=timezone.now() - timedelta(seconds=61)
        )
        resp = self.client.post(
            "/api/auth/resend-registration-otp/", {"email": "sari@x.local"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(mail.outbox), 2)
        new_code = extract_otp(mail.outbox[1])

        ok = self.client.post(
            "/api/auth/verify-registration/",
            {"username_or_email": "sari@x.local", "otp": new_code},
            format="json",
        )
        self.assertEqual(ok.status_code, 200)


class PasswordResetOTPTests(APITestCase):
    def setUp(self):
        mail.outbox = []
        self.user = User.objects.create_user("budi", "budi@x.local", STRONG)

    def test_forgot_email_tidak_terdaftar_tetap_generik(self):
        resp = self.client.post(
            "/api/auth/forgot-password/", {"email": "tidakada@x.local"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("terdaftar", resp.data["detail"])
        self.assertEqual(len(mail.outbox), 0)

    def test_alur_lengkap_reset_password(self):
        # Token login lama harus dicabut setelah reset.
        old_token = Token.objects.create(user=self.user)

        resp = self.client.post(
            "/api/auth/forgot-password/", {"email": "budi@x.local"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        code = extract_otp(mail.outbox[0])

        # OTP salah ditolak.
        bad = self.client.post(
            "/api/auth/verify-password-reset-otp/",
            {"email": "budi@x.local", "otp": "000000" if code != "000000" else "111111"},
            format="json",
        )
        self.assertEqual(bad.status_code, 400)

        # OTP benar → token reset.
        ok = self.client.post(
            "/api/auth/verify-password-reset-otp/",
            {"email": "budi@x.local", "otp": code},
            format="json",
        )
        self.assertEqual(ok.status_code, 200)
        reset_token = ok.data["reset_token"]

        # Password lemah ditolak dan token tidak hangus.
        weak = self.client.post(
            "/api/auth/confirm-password-reset/",
            {"reset_token": reset_token, "new_password": "123"},
            format="json",
        )
        self.assertEqual(weak.status_code, 400)

        done = self.client.post(
            "/api/auth/confirm-password-reset/",
            {"reset_token": reset_token, "new_password": NEW_STRONG},
            format="json",
        )
        self.assertEqual(done.status_code, 200)

        # Token lama login dicabut; token reset tidak bisa dipakai ulang.
        self.assertFalse(Token.objects.filter(key=old_token.key).exists())
        replay = self.client.post(
            "/api/auth/confirm-password-reset/",
            {"reset_token": reset_token, "new_password": "LainLagi789!"},
            format="json",
        )
        self.assertEqual(replay.status_code, 400)

        # Password lama gagal, yang baru berhasil.
        old_login = self.client.post(
            "/api/auth/login/",
            {"username_or_email": "budi@x.local", "password": STRONG},
            format="json",
        )
        self.assertEqual(old_login.status_code, 401)
        new_login = self.client.post(
            "/api/auth/login/",
            {"username_or_email": "budi@x.local", "password": NEW_STRONG},
            format="json",
        )
        self.assertEqual(new_login.status_code, 200)

        # Audit log tercatat.
        events = set(
            SecurityAuditLog.objects.filter(user=self.user).values_list("event_type", flat=True)
        )
        self.assertIn(SecurityEvent.PASSWORD_RESET_OTP_VERIFIED, events)
        self.assertIn(SecurityEvent.PASSWORD_RESET_COMPLETED, events)
        self.assertIn(SecurityEvent.OTP_VERIFICATION_FAILED, events)

    def test_forgot_ulangan_dalam_cooldown_tidak_mengirim_ulang(self):
        self.client.post("/api/auth/forgot-password/", {"email": "budi@x.local"}, format="json")
        self.assertEqual(len(mail.outbox), 1)
        resp = self.client.post(
            "/api/auth/forgot-password/", {"email": "budi@x.local"}, format="json"
        )
        # Respons tetap generik, tetapi email baru tidak dikirim (cooldown).
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)


class EmailDeliveryCommandTests(APITestCase):
    """Pengiriman email OTP memakai backend email Django yang terkonfigurasi."""

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        DEFAULT_FROM_EMAIL="BKMM LAREH <otp@bkmm.local>",
    )
    def test_send_test_email_command_mengirim_ke_inbox_backend(self):
        mail.outbox = []
        out = StringIO()
        call_command("send_test_email", "tujuan@contoh.local", stdout=out)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["tujuan@contoh.local"])
        self.assertIn("Tes konfigurasi email", mail.outbox[0].subject)
        self.assertIn("terkirim ke tujuan@contoh.local", out.getvalue())

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend")
    def test_send_test_email_command_smtp_tanpa_kredensial_memberi_petunjuk(self):
        from django.core.management.base import CommandError

        with override_settings(EMAIL_HOST_USER="", EMAIL_HOST_PASSWORD=""):
            with self.assertRaisesMessage(CommandError, "file .env"):
                call_command("send_test_email", "tujuan@contoh.local", stdout=StringIO())
