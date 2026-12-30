"""Uji ulasan pesanan + analisis sentimen (NLP leksikon).

Cakupan: mesin analisis (positif/negatif/netral, negasi, penguat,
bigram), pengiriman ulasan setelah pesanan selesai, pembatasan akses,
penyimpanan ulasan, dan tampilan hasil analisis di panel staf BKMM.
"""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking, BookingStatus, Review, ReviewSentiment
from bookings.sentiment import analyze, label_id

User = get_user_model()
STRONG = "KuatSekali123!"


class SentimentEngineTests(TestCase):
    def test_positif(self):
        label, score = analyze("Pelayanannya sangat bagus dan ramah sekali")
        self.assertEqual(label, "positive")
        self.assertGreater(score, 0)

    def test_negatif(self):
        label, score = analyze("Pelayanannya buruk dan sangat mengecewakan")
        self.assertEqual(label, "negative")
        self.assertLess(score, 0)

    def test_netral(self):
        label, score = analyze("Acara digunakan pada hari Senin")
        self.assertEqual(label, "neutral")
        self.assertEqual(score, 0)

    def test_negasi_membalik_sentimen(self):
        # "tidak ramah" -> negatif; "tidak jelek" -> justru positif
        self.assertEqual(analyze("petugasnya tidak ramah")[0], "negative")
        self.assertEqual(analyze("hasilnya tidak jelek")[0], "positive")

    def test_penguat_menguatkan_skor(self):
        _, biasa = analyze("bagus")
        _, kuat = analyze("sangat bagus")
        self.assertGreater(kuat, biasa)

    def test_bigram_luar_biasa(self):
        label, score = analyze("Semuanya luar biasa")
        self.assertEqual(label, "positive")
        self.assertGreaterEqual(score, 1)

    def test_kosong_atau_tanpa_kata_bermakna(self):
        self.assertEqual(analyze("")[0], "neutral")
        self.assertEqual(analyze(None)[0], "neutral")

    def test_label_id(self):
        self.assertEqual(label_id("positive"), "Positif")
        self.assertEqual(label_id("negative"), "Negatif")
        self.assertEqual(label_id("neutral"), "Netral")

    def test_stemming_imbuhan(self):
        # kata ber-imbuhan tetap dikenali leksikonnya
        self.assertEqual(analyze("Pelayanannya memuaskan sekali")[0], "positive")
        self.assertEqual(analyze("Acaranya tertunda berjam-jam")[0], "negative")
        self.assertEqual(analyze("Petugasnya menyebalkan sekali")[0], "negative")
        self.assertEqual(analyze("Mengganggu dan membingungkan")[0], "negative")

    def test_singkatan_dan_bahasa_gaul(self):
        # singkatan chat: gk/jls/jlk harus dinormalisasi dulu
        self.assertEqual(analyze("gk jls, jlk gk bagus")[0], "negative")
        self.assertEqual(analyze("gk bagus")[0], "negative")
        self.assertEqual(analyze("jlek parah")[0], "negative")
        self.assertEqual(analyze("acaranya gk sesuai, jelek")[0], "negative")
        self.assertEqual(analyze("tp lambat bgt, jls jelek")[0], "negative")
        # gaul positif juga tetap terbaca
        self.assertEqual(analyze("yang penting gpp, udh oke")[0], "positive")

    def test_negasi_tidak_menjangkau_kata_bermakna_lain(self):
        # "gak jelas jelek" -> "jelek" tidak ikut ke-flip oleh "gak"
        label, score = analyze("gak jelas jelek")
        self.assertEqual(label, "negative")
        self.assertLess(score, 0)

    def test_kasus_umum_lengkap(self):
        kasus = [
            ("Pelayanannya sangat bagus dan ramah", "positive"),
            ("hasilnya tidak jelek", "positive"),
            ("petugasnya tidak ramah", "negative"),
            ("Acara digunakan pada hari Senin", "neutral"),
            ("Semuanya luar biasa", "positive"),
            ("Tim sudah bekerja dengan hati-hati", "neutral"),
            ("Pembayarannya lambat dan ribet", "negative"),
        ]
        for teks, harapan in kasus:
            with self.subTest(teks=teks):
                self.assertEqual(analyze(teks)[0], harapan)


class ReviewFlowTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            "pelanggan1", "pelanggan1@x.local", STRONG, role="client",
        )
        self.other = User.objects.create_user(
            "pelanggan2", "pelanggan2@x.local", STRONG, role="client",
        )
        self.staff = User.objects.create_user(
            "staf1", "staf1@x.local", STRONG, role="admin_bkmm",
        )
        now = timezone.now()
        self.booking = Booking.objects.create(
            customer=self.customer,
            status=BookingStatus.COMPLETED,
            event_start_at=now,
            event_location="Aula Utama",
            total_price=Decimal("500000"),
        )
        self.url = reverse("pages:review_submit", args=[self.booking.pk])
        self.detail_url = reverse("pages:order_detail", args=[self.booking.pk])

    def test_kirim_ulasan_setelah_selesai(self):
        self.client.login(username="pelanggan1", password=STRONG)
        resp = self.client.post(
            self.url,
            {"comment": "Pelayanannya sangat bagus dan ramah", "rating": 5},
            SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(resp.status_code, 302)

        review = Review.objects.get(booking=self.booking)
        self.assertEqual(review.sentiment, ReviewSentiment.POSITIVE)
        self.assertGreater(review.score, 0)
        self.assertEqual(review.rating, 5)

        # ulasan tampil di halaman detail pesanan
        resp = self.client.get(self.detail_url, SERVER_NAME="127.0.0.1")
        self.assertContains(resp, "sangat bagus dan ramah")
        self.assertContains(resp, "Sentimen: Positif")

    def test_ulasan_negatif_terdeteksi(self):
        self.client.login(username="pelanggan1", password=STRONG)
        self.client.post(
            self.url,
            {"comment": "Acara terlambat dan pelayanannya buruk", "rating": 2},
            SERVER_NAME="127.0.0.1",
        )
        review = Review.objects.get(booking=self.booking)
        self.assertEqual(review.sentiment, ReviewSentiment.NEGATIVE)
        self.assertEqual(review.rating, 2)

    def test_rating_wajib_dipilih(self):
        # tanpa rating -> ulasan tidak tersimpan
        self.client.login(username="pelanggan1", password=STRONG)
        self.client.post(
            self.url, {"comment": "ulasan tanpa bintang"},
            SERVER_NAME="127.0.0.1",
        )
        self.assertFalse(Review.objects.filter(booking=self.booking).exists())

        # rating di luar 1-5 -> juga ditolak
        self.client.post(
            self.url, {"comment": "rating tidak valid", "rating": 9},
            SERVER_NAME="127.0.0.1",
        )
        self.assertFalse(Review.objects.filter(booking=self.booking).exists())

    def test_belum_selesai_tidak_bisa_ulas(self):
        self.booking.status = BookingStatus.CONFIRMED
        self.booking.save(update_fields=["status"])
        self.client.login(username="pelanggan1", password=STRONG)
        resp = self.client.post(
            self.url,
            {"comment": "sudah selesai pelayanannya", "rating": 4},
            SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Review.objects.filter(booking=self.booking).exists())

    def test_kartu_ulasan_selalu_tampil_meski_belum_selesai(self):
        # kartu Ulasan tidak boleh hilang; hanya formulirnya yang dikunci
        self.booking.status = BookingStatus.CONFIRMED
        self.booking.save(update_fields=["status"])
        self.client.login(username="pelanggan1", password=STRONG)
        resp = self.client.get(self.detail_url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Ulasan dapat diberikan setelah pesanan berstatus")
        self.assertContains(resp, "Terkonfirmasi")
        self.assertNotContains(resp, 'name="rating"')  # formulir belum aktif

    def test_kartu_ulasan_pesanan_dibatalkan(self):
        self.booking.status = BookingStatus.CANCELLED
        self.booking.save(update_fields=["status"])
        self.client.login(username="pelanggan1", password=STRONG)
        resp = self.client.get(self.detail_url, SERVER_NAME="127.0.0.1")
        self.assertContains(resp, "Pesanan ini dibatalkan")
        self.assertNotContains(resp, 'name="rating"')

    def test_pihak_lain_tidak_bisa_ulas(self):
        self.client.login(username="pelanggan2", password=STRONG)
        resp = self.client.post(
            self.url,
            {"comment": "ikut mengulas pesanan orang", "rating": 3},
            SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(resp.status_code, 404)

    def test_tanpa_login_ke_halaman_masuk(self):
        resp = self.client.post(
            self.url,
            {"comment": "isi ulasan", "rating": 5},
            SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("pages:login"), resp["Location"])

    def test_ulasan_pendek_ditolak(self):
        self.client.login(username="pelanggan1", password=STRONG)
        self.client.post(
            self.url,
            {"comment": "ok", "rating": 5},
            SERVER_NAME="127.0.0.1",
        )
        self.assertFalse(Review.objects.filter(booking=self.booking).exists())

    def test_ubah_ulasan_menghitung_ulang_sentimen(self):
        self.client.login(username="pelanggan1", password=STRONG)
        self.client.post(
            self.url,
            {"comment": "pelayanan sangat buruk dan lambat", "rating": 1},
            SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(
            Review.objects.get(booking=self.booking).sentiment,
            ReviewSentiment.NEGATIVE,
        )

        # ubah jadi positif -> sentimen ikut berubah
        self.client.post(
            self.url,
            {"comment": "akhirnya sangat bagus dan cepat", "rating": 4},
            SERVER_NAME="127.0.0.1",
        )
        review = Review.objects.get(booking=self.booking)
        self.assertEqual(review.sentiment, ReviewSentiment.POSITIVE)
        self.assertEqual(review.rating, 4)
        self.assertEqual(Review.objects.count(), 1)  # tetap satu ulasan


class ReviewAdminPageTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            "staf1", "staf1@x.local", STRONG, role="admin_bkmm",
        )
        self.customer = User.objects.create_user(
            "pelanggan1", "pelanggan1@x.local", STRONG, role="client",
        )
        now = timezone.now()
        self.done = Booking.objects.create(
            customer=self.customer, status=BookingStatus.COMPLETED,
            event_start_at=now, event_location="Aula",
            total_price=Decimal("100000"),
        )
        Review.objects.create(
            booking=self.done, comment="sangat memuaskan",
            sentiment=ReviewSentiment.POSITIVE, score=3.0, rating=5,
        )
        # satu pesanan selesai tanpa ulasan
        Booking.objects.create(
            customer=self.customer, status=BookingStatus.COMPLETED,
            event_start_at=now, event_location="Gedung",
            total_price=Decimal("200000"),
        )
        self.url = reverse("pages:kelola_reviews")

    def test_staf_bisa_melihat_halaman_ulasan(self):
        self.client.login(username="staf1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Analisis sentimen ulasan pelanggan")
        self.assertContains(resp, "sangat memuaskan")  # isi ulasan
        self.assertContains(resp, "Positif")  # label sentimen
        self.assertContains(resp, "Belum Berkomentar")  # daftar pending

    def test_statistik_tampil(self):
        self.client.login(username="staf1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.context["stats"]["total"], 1)
        self.assertEqual(resp.context["stats"]["positive"], 1)
        self.assertEqual(resp.context["stats"]["negative"], 0)
        self.assertEqual(resp.context["stats"]["avg_rating"], 5.0)
        self.assertEqual(len(resp.context["pending_reviews"]), 1)

    def test_bintang_tampil_di_panel(self):
        self.client.login(username="staf1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertContains(resp, "★★★★★")  # kolom rating
        self.assertContains(resp, "Rata-rata rating")

    def test_bintang_tampil_di_detail_pesanan(self):
        self.client.login(username="pelanggan1", password=STRONG)
        resp = self.client.get(
            reverse("pages:order_detail", args=[self.done.pk]),
            SERVER_NAME="127.0.0.1",
        )
        self.assertContains(resp, "★★★★★")
        self.assertContains(resp, "(5/5)")

    def test_filter_sentimen(self):
        self.client.login(username="staf1", password=STRONG)
        resp = self.client.get(
            self.url, {"sentiment": "negative"}, SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.context["reviews"]), 0)

        resp = self.client.get(
            self.url, {"sentiment": "positive"}, SERVER_NAME="127.0.0.1",
        )
        self.assertEqual(len(resp.context["reviews"]), 1)

    def test_client_tidak_bisa_akses_panel_ulasan(self):
        self.client.login(username="pelanggan1", password=STRONG)
        resp = self.client.get(self.url, SERVER_NAME="127.0.0.1")
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("pages:catalog"), resp["Location"])

    def test_menu_ulasan_tampil_untuk_staf(self):
        self.client.login(username="staf1", password=STRONG)
        resp = self.client.get(
            reverse("pages:kelola_dashboard"), SERVER_NAME="127.0.0.1",
        )
        self.assertContains(resp, "Ulasan")
