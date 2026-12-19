"""Tests autentikasi dan role aplikasi accounts."""

from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Role

User = get_user_model()
STRONG = "KuatSekali123!"


class RoleFlagTests(APITestCase):
    def test_flags_sinkron_dengan_role(self):
        superadmin = User.objects.create_superuser("sa", "sa@x.local", STRONG)
        admin_bkmm = User.objects.create_user("ab", "ab@x.local", STRONG, role=Role.ADMIN_BKMM)
        client = User.objects.create_user("cl", "cl@x.local", STRONG, role=Role.CLIENT)

        self.assertEqual(superadmin.role, Role.SUPERADMIN)
        self.assertTrue(superadmin.is_superuser and superadmin.is_staff)
        self.assertTrue(admin_bkmm.is_staff and not admin_bkmm.is_superuser)
        self.assertFalse(client.is_staff or client.is_superuser)
        # Profil otomatis dibuat signal untuk semua user.
        self.assertTrue(hasattr(client, "profile"))


class AuthFlowTests(APITestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(
            "budi", "budi@x.local", STRONG, role=Role.CLIENT
        )
        self.admin_user = User.objects.create_user(
            "adminbkmm", "admin@x.local", STRONG, role=Role.ADMIN_BKMM
        )
        self.superadmin = User.objects.create_superuser("root", "root@x.local", STRONG)

    def _login(self, identifier, password=STRONG):
        return self.client.post(
            "/api/auth/login/", {"username_or_email": identifier, "password": password}, format="json"
        )

    def test_register_client_berhasil(self):
        resp = self.client.post(
            "/api/auth/register/",
            {
                "username": "sari", "email": "sari@x.local", "password": STRONG,
                "role": "client", "phone": "0812",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data["user"]["role"], "client")
        self.assertEqual(resp.data["user"]["profile"]["phone"], "0812")
        # Akun registrasi publik belum aktif sampai OTP diverifikasi (lihat test_otp.py).
        self.assertFalse(resp.data["user"]["is_active"])

    def test_register_pic_tanpa_kampus_ditolak(self):
        resp = self.client.post(
            "/api/auth/register/",
            {
                "username": "picx", "email": "picx@x.local", "password": STRONG,
                "role": "pic_kampus",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 400)

    def test_register_role_admin_ditolak(self):
        resp = self.client.post(
            "/api/auth/register/",
            {
                "username": "evil", "email": "evil@x.local", "password": STRONG,
                "role": "admin_bkmm",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertFalse(User.objects.filter(username="evil").exists())

    def test_login_email_dan_me(self):
        resp = self._login("budi@x.local")
        self.assertEqual(resp.status_code, 200)
        token = resp.data["token"]
        self.assertEqual(resp.data["user"]["role"], "client")

        me = self.client.get("/api/auth/me/", HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["username"], "budi")

    def test_login_salah_password_401(self):
        self.assertEqual(self._login("budi", "salah12345").status_code, 401)

    def test_logout_menghapus_token(self):
        token = self._login("budi").data["token"]
        out = self.client.post("/api/auth/logout/", HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(out.status_code, 204)
        self.assertFalse(Token.objects.filter(key=token).exists())
        self.assertEqual(
            self.client.get("/api/auth/me/", HTTP_AUTHORIZATION=f"Token {token}").status_code,
            401,
        )

    def test_superadmin_bisa_membuat_admin_bkmm(self):
        self.client.force_authenticate(self.superadmin)
        resp = self.client.post(
            "/api/auth/users/",
            {
                "username": "admin2", "email": "admin2@x.local", "password": STRONG,
                "role": "admin_bkmm",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201)
        created = User.objects.get(username="admin2")
        self.assertEqual(created.role, Role.ADMIN_BKMM)
        self.assertTrue(created.is_staff)

    def test_admin_bkmm_tidak_bisa_membuat_user_dan_tidak_melihat_superadmin(self):
        self.client.force_authenticate(self.admin_user)
        resp = self.client.post(
            "/api/auth/users/",
            {"username": "x1", "email": "x1@x.local", "password": STRONG, "role": "client"},
            format="json",
        )
        self.assertEqual(resp.status_code, 403)

        listing = self.client.get("/api/auth/users/")
        usernames = [u["username"] for u in listing.data["results"]]
        self.assertIn("budi", usernames)
        self.assertNotIn("root", usernames)

    def test_client_tidak_bisa_melihat_manajemen_user(self):
        self.client.force_authenticate(self.client_user)
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 403)

    def test_ganti_password(self):
        token = self._login("budi").data["token"]
        resp = self.client.post(
            "/api/auth/change-password/",
            {"current_password": STRONG, "new_password": "BaruSekali456!"},
            HTTP_AUTHORIZATION=f"Token {token}",
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        # Token lama dicabut; login dengan password baru berhasil.
        self.assertFalse(Token.objects.filter(key=token).exists())
        self.assertEqual(self._login("budi", "BaruSekali456!").status_code, 200)
