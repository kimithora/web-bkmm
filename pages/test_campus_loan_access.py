"""Uji pembatasan halaman peminjaman antar kampus khusus PIC kampus.

Client biasa tidak boleh melihat menu maupun membuka halaman
peminjaman antar kampus; PIC kampus tetap bisa; staf diarahkan ke
panel kelola.
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()
STRONG = "KuatSekali123!"


class CampusLoanAccessTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(
            "client1", "client1@x.local", STRONG, role="client",
        )
        self.pic = User.objects.create_user(
            "pic1", "pic1@x.local", STRONG, role="pic_kampus",
        )
        self.staff = User.objects.create_user(
            "staf1", "staf1@x.local", STRONG, role="admin_bkmm",
        )
        self.url = reverse("pages:campus_loans")

    def test_client_biasa_ditolak_dari_halaman_peminjaman(self):
        self.client.login(username="client1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("pages:order_list"), resp["Location"])

        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1", follow=True)
        self.assertContains(resp, "hanya tersedia untuk akun PIC kampus")

    def test_client_biasa_tidak_melihat_menu_peminjaman(self):
        self.client.login(username="client1", password=STRONG)
        resp = self.client.get(
            reverse("pages:order_list"), SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, "Peminjaman Kampus")
        self.assertNotContains(resp, "Inventaris Kampus")

    def test_client_biasa_ditolak_dari_url_batal(self):
        self.client.login(username="client1", password=STRONG)
        resp = self.client.post(
            reverse("pages:campus_loan_cancel", args=[999]),
            SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("pages:order_list"), resp["Location"])

    def test_pic_kampus_bisa_akses_dan_melihat_menu(self):
        self.client.login(username="pic1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 200)

        resp = self.client.get(
            reverse("pages:order_list"), SERVER_NAME="127.0.0.1",
        )
        self.assertContains(resp, "Peminjaman Kampus")
        self.assertContains(resp, "Inventaris Kampus")

    def test_staf_dialihkan_ke_panel_kelola(self):
        self.client.login(username="staf1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("pages:kelola_dashboard"), resp["Location"])

    def test_tanpa_login_ke_halaman_masuk(self):
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("pages:login"), resp["Location"])
