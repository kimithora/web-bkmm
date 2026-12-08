"""Kirim email tes untuk memverifikasi konfigurasi SMTP (mis. OTP tidak sampai).

Contoh:
    python manage.py send_test_email kamu@example.com

Konfigurasi dibaca dari environment / backend/.env (lihat backend/.env.example).
Password SMTP tidak pernah dicetak oleh command ini.
"""

import smtplib

from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Kirim email tes untuk memastikan OTP benar-benar terkirim ke inbox."

    def add_arguments(self, parser):
        parser.add_argument("email", help="Alamat email tujuan tes")

    def handle(self, *args, **options):
        backend = getattr(settings, "EMAIL_BACKEND", "")
        using_smtp = backend.endswith("smtp.EmailBackend")

        self.stdout.write(f"EMAIL_BACKEND : {backend}")
        if using_smtp:
            self.stdout.write(f"EMAIL_HOST    : {settings.EMAIL_HOST}:{settings.EMAIL_PORT}")
            self.stdout.write(f"EMAIL_USER    : {settings.EMAIL_HOST_USER or '(kosong)'}")
            self.stdout.write(f"EMAIL_TLS/SSL : {settings.EMAIL_USE_TLS}/{settings.EMAIL_USE_SSL}")
            if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
                raise CommandError(
                    "Kredensial SMTP masih kosong. Isi DJANGO_EMAIL_HOST_USER dan "
                    "DJANGO_EMAIL_HOST_PASSWORD (App Password Gmail) di backend/.env, "
                    "lalu restart server Django."
                )
        self.stdout.write(f"FROM          : {settings.DEFAULT_FROM_EMAIL}")

        try:
            sent = send_mail(
                subject="[BKMM] Tes konfigurasi email",
                message=(
                    "Email tes dari sistem BKMM/LAREH berhasil dikirim.\n\n"
                    "Jika pesan ini masuk ke inbox Anda, kode OTP registrasi dan "
                    "reset password juga akan terkirim ke alamat ini.\n"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[options["email"]],
                fail_silently=False,
            )
        except (smtplib.SMTPException, OSError) as exc:
            raise CommandError(
                f"Gagal mengirim email: {exc}. Periksa backend/.env "
                "(host, port, App Password), lalu coba lagi."
            ) from exc

        if not sent:
            raise CommandError("Email tidak terkirim (backend mengembalikan 0).")
        self.stdout.write(
            self.style.SUCCESS(f"Email tes terkirim ke {options['email']}. Cek inbox/spam Anda.")
        )
