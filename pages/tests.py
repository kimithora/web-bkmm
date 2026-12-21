"""Uji halaman registrasi + verifikasi OTP (server-rendered, pages).

Regression: field `birth_date` yang kosong ('') dulu membuat validasi DRF
gagal tanpa pesan error apa pun (field itu tidak ada di template), sehingga
registrasi selalu diam-diam gagal.
"""

import re

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

User = get_user_model()


class RegisterFlowTests(TestCase):
    def setUp(self):
        # ALLOWED_HOSTS berisi 127.0.0.1 — test client harus memakainya.
        self.app = Client(SERVER_NAME='127.0.0.1')

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.console.EmailBackend')
    def test_register_verifikasi_dan_login(self):
        # 1. Form registrasi tampil.
        resp = self.app.get(reverse('pages:register'))
        self.assertEqual(resp.status_code, 200)
        csrf = re.search(
            rb'name="csrfmiddlewaretoken" value="([^"]+)"', resp.content,
        ).group(1).decode()

        # 2. Kirim data registrasi — birth_date/tidak diisi tidak boleh
        #    membuat validasi gagal diam-diam.
        resp = self.app.post(reverse('pages:register'), {
            'csrfmiddlewaretoken': csrf,
            'first_name': 'Uji', 'last_name': 'Daftar',
            'username': 'ujidaftar', 'email': 'ujidaftar@example.com',
            'phone': '081234567890', 'role': 'client',
            'password': 'TestPassword123!', 'password2': 'TestPassword123!',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/register/verify/', resp.get('Location', ''))

        user = User.objects.get(username='ujidaftar')
        self.assertFalse(user.is_active)  # nonaktif sampai OTP diverifikasi

        # 3. Email backend console = email tidak benar-benar terkirim,
        #    maka kode OTP harus tampil di halaman verifikasi.
        resp = self.app.get(reverse('pages:verify'))
        self.assertEqual(resp.status_code, 200)
        alerts = re.findall(
            rb'<div class="alert[^"]*"[^>]*>(.*?)</div>', resp.content, re.S,
        )
        code = None
        for alert in alerts:
            m = re.search(rb'(\d{6})', re.sub(rb'<[^>]+>', b'', alert))
            if m:
                code = m.group(1).decode()
                break
        self.assertIsNotNone(code, 'kode OTP tidak tampil di halaman verifikasi')

        # 4. Verifikasi kode → akun aktif + langsung login.
        csrf = re.search(
            rb'name="csrfmiddlewaretoken" value="([^"]+)"', resp.content,
        ).group(1).decode()
        resp = self.app.post(reverse('pages:verify'), {
            'csrfmiddlewaretoken': csrf, 'otp': code,
        })
        self.assertEqual(resp.status_code, 302)

        user.refresh_from_db()
        self.assertTrue(user.is_active)

        resp = self.app.get(reverse('pages:profile'))
        self.assertEqual(resp.status_code, 200)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.console.EmailBackend')
    def test_register_validation_error_tampil_di_form(self):
        """Data tidak valid harus menampilkan pesan error, bukan halaman bersih."""
        resp = self.app.get(reverse('pages:register'))
        csrf = re.search(
            rb'name="csrfmiddlewaretoken" value="([^"]+)"', resp.content,
        ).group(1).decode()

        resp = self.app.post(reverse('pages:register'), {
            'csrfmiddlewaretoken': csrf,
            'first_name': '', 'last_name': '',
            'username': 'x', 'email': 'bukan-email',
            'phone': '', 'role': 'client',
            'password': 'pendek', 'password2': 'pendek',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'is-invalid', resp.content)
        self.assertFalse(User.objects.filter(username='x').exists())
