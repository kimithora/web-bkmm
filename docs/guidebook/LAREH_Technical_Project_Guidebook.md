# LAREH — Buku Panduan Proyek

**Proyek:** WEB-BKMM / LAREH (Sistem Informasi Layanan dan Manajemen Kebudayaan BKMM Jawa Barat)
**Jenis dokumen:** Buku panduan proyek (*Technical Project Guidebook*)
**Tanggal audit:** 2026-04-08 (verifikasi statistik dan endpoint: 2026-12-29)
**Penyempurnaan isi & bahasa:** 2026-12-30 (ditambah penjelasan rinci berbahasa sederhana)
**Sumber kebenaran:** Source code aktual repository `web-bkmm` (working tree lokal; baseline sebelum output guidebook)

> **Catatan audit:** Dokumen ini disusun berdasarkan pemeriksaan struktur repository, file konfigurasi, model, URL, view, template, aset statis, dan dokumen proyek aktual. Jika ada perbedaan antara dokumentasi lama dan implementasi, dokumen ini memprioritaskan implementasi aktual dan mencatat perbedaannya.

> **Cara membaca dokumen ini:** Penulisannya sengaja dibuat sederhana. Setiap kali muncul istilah teknis (misalnya *API*, *OTP*, *template*, *database*), artinya dijelaskan singkat di tempat itu. Kalau ada istilah yang masih bingung, cek **BAB XVIII — Glosarium dan Tanya Jawab** di akhir dokumen.

---

## Daftar Isi

- BAB I — Pengenalan Proyek
- BAB II — Teknologi dan Lingkungan Pengembangan
- BAB III — Struktur Direktori Proyek
- BAB IV — Inventarisasi dan Statistik File
- BAB V — Katalog File Source Code
- BAB VI — Arsitektur Sistem
- BAB VII — Database dan Model Data
- BAB VIII — Pemetaan Fitur dan Lokasi Kode
- BAB IX — Sistem Pengguna dan Role
- BAB X — Alur Bisnis Sistem
- BAB XI — API dan Routing
- BAB XII — Desain Antarmuka dan Frontend
- BAB XIII — Laporan, Analytics, dan Pengolahan Data
- BAB XIV — Konfigurasi dan Deployment
- BAB XV — Panduan Pengembangan dan Pemeliharaan
- BAB XVI — Status dan Evaluasi Proyek
- BAB XVII — Indeks dan Referensi Teknis
- BAB XVIII — Glosarium dan Tanya Jawab

---

## BAB I — Pengenalan Proyek

### 1.1 Nama Proyek

**LAREH** adalah nama sistem pada repository `web-bkmm`. Nama folder kerjanya `web-bkmm`, tetapi sistem yang dibangun di dalamnya bernama LAREH.

### 1.2 Identitas dan Kepanjangan

Berdasarkan `README.md` dan konten halaman: **LAREH — Sistem Informasi Layanan dan Manajemen Kebudayaan BKMM Jawa Barat**.

Artinya sederhana: ini adalah **sistem komputer untuk mengurus urusan layanan dan kebudayaan di BKMM Jawa Barat** — mulai dari katalog layanan, pemesanan, jadwal, barang inventaris, pembayaran, sampai laporan — semuanya dikerjakan lewat satu aplikasi web, tidak lagi lewat buku tulis atau file Excel yang tersebar.

Tagline proyek: *"Sakali Aie Gadang, Sakali Tapian Baraliah."*

### 1.3 Latar Belakang

LAREH dikembangkan untuk mendukung kebutuhan operasional Badan Kesatuan Mahasiswa Minang (BKMM) Jawa Barat, khususnya unit/layanan *Rantak Alam Wedding Organizer* (berdasarkan narasi README/terms).

Dulu, kegiatan seperti pemesanan paket kesenian, pencatatan pembayaran, dan inventaris perlengkapan kemungkinan besar diurus manual: dicatat di buku, disimpan di file Excel, atau bahkan lewat chat. Akibatnya data gampang tercecer, status pesanan sulit dilacak, dan staf harus menanyakan hal yang sama berulang kali. LAREH dibangun untuk menggantikan cara kerja yang tersebar itu dengan satu sistem yang rapi dan tercatat.

### 1.4 Tujuan Sistem

- Menyediakan **portal publik** supaya orang bisa melihat informasi layanan, paket, galeri foto, dan cara memesan — tanpa harus login dulu.
- Menyediakan **akun pelanggan (client) dan PIC kampus** supaya mereka bisa memesan layanan atau perlengkapan sendiri dari rumah/kantor, kapan saja.
- Menyediakan **panel kelola untuk staf BKMM** supaya semua urusan operasional (pesanan, jadwal, pembayaran, laporan) bisa dikelola dari satu tempat.
- Menyediakan **API** (artinya: pintu khusus supaya aplikasi lain bisa mengambil/mengirim data ke LAREH secara otomatis) untuk operasi data inti.
- Mendukung **pencatatan transaksi operasional** — booking, pembayaran, inventaris, jadwal, laporan — semuanya tersimpan rapi dan bisa dilihat riwayatnya.

### 1.5 Permasalahan yang Ingin Diselesaikan

| Masalah sebelumnya | Cara LAREH menjawabnya |
|---|---|
| Layanan/paket kesenian dikelola manual dan tersebar | Semua layanan dan paket terkumpul di satu katalog digital |
| Pesanan tidak bisa dilacak statusnya | Setiap pesanan punya kode, status, dan riwayat perubahan status |
| Inventaris tidak terkontrol, peminjaman antar kampus tidak jelas | Ada catatan barang, reservasi untuk pesanan, dan pengajuan peminjaman berstatus |
| Pembayaran tidak ada bukti yang tercatat rapi | Customer upload bukti bayar, staf verifikasi, semuanya terarsip |
| Tidak ada ringkasan operasional dan dokumentasi kegiatan | Dashboard staf, halaman laporan, dan galeri foto kegiatan |

### 1.6 Ruang Lingkup Sistem

**Sudah berjalan (aktual):**

- Pendaftaran akun dengan verifikasi kode OTP lewat email, login, dan lupa password.
- Halaman profil pribadi.
- Katalog layanan dan paket.
- Pemesanan (booking) beserta riwayat statusnya.
- Jadwal dan kelompok seniman.
- Inventaris barang, reservasi barang untuk pesanan, dan peminjaman antar kampus.
- Pembayaran: upload bukti, verifikasi oleh staf, dan invoice (tagihan).
- Galeri foto kegiatan.
- Laporan dan dashboard staf.
- Manajemen pengguna.
- API (pintu data untuk aplikasi lain) untuk modul-modul inti.

**Belum ada / masih sebagian (berdasarkan audit):**

- API khusus untuk peminjaman antar kampus belum ada (tampilan web dan datanya sudah ada).
- Analitik canggih berbasis machine learning belum ada (yang ada analisis sentimen sederhana berbasis kamus kata).
- Notifikasi otomatis real-time (misalnya notifikasi push saat status pesanan berubah) belum ditemukan.
- Integrasi payment gateway (bayar otomatis langsung dari aplikasi) belum ditemukan — pembayaran masih manual lewat transfer/QRIS lalu upload bukti.

### 1.7 Target Pengguna

1. **Pengunjung / pelanggan umum (client)** — orang yang melihat katalog dan memesan layanan.
2. **PIC Kampus** — perwakilan kampus yang memesan dan juga bisa mengajukan peminjaman barang inventaris antar kampus.
3. **Admin BKMM** — staf yang mengurus operasional harian lewat panel `/kelola/`.
4. **Superadmin** — pengguna paling tinggi haknya, bisa mengurus semua termasuk pengguna lain.

### 1.8 Manfaat Sistem

- **Satu tempat untuk semua data** — layanan, booking, inventaris, dan pembayaran tidak lagi tersebar.
- **Jejak status selalu tercatat** — siapa mengubah apa, kapan, bisa dilacak; akun juga dicatat aktivitas keamanannya.
- **Hak akses jelas** — tiap peran hanya bisa masuk ke bagian yang menjadi wewenangnya.
- **Dokumentasi dan pelaporan mudah** — galeri kegiatan dan laporan operasional bisa dibuka kapan saja.

### 1.9 Gambaran Umum Cara Kerja

LAREH adalah aplikasi web yang dibangun dengan **Django** (Django = kerangka kerja Python untuk membuat aplikasi web; dengan Django, kita tidak perlu membuat dari nol urusan login, database, dan halaman web).

Cara kerjanya secara sederhana:

1. **Pengguna membuka browser** lalu mengetik alamat LAREH (misalnya `http://127.0.0.1:8100/`).
2. **Server LAREH menerima permintaan** itu, lalu mencari *view* (fungsi Python yang bertugas menangani satu halaman) yang cocok dengan alamat yang diminta.
3. **View membaca/menulis data** ke database (SQLite — file database sederhana yang berbentuk satu file `db.sqlite3`).
4. **View menyusun halaman HTML** dari *template* (kerangka tampilan yang sudah dirancang), diisi data dari database.
5. **Browser menampilkan halaman** itu ke pengguna.

Selain halaman web, LAREH juga punya **API** di `/api/*`. API ini semacam "pintu belakang" berformat JSON untuk aplikasi lain (atau tools seperti Postman) supaya bisa membaca/mengirim data tanpa harus lewat halaman web.

File yang diupload pengguna (bukti bayar, foto galeri, surat rekomendasi, dan sebagainya) disimpan di folder `media/`.

### 1.10 "Cerita sehari-hari" — bagaimana LAREH dipakai

Untuk memahami sistem ini dengan bahasa paling sederhana, ini gambaran satu hari pemakaian:

**Sebagai pelanggan (client):**

1. Buka halaman utama → lihat daftar layanan dan paket di katalog.
2. Daftar akun → masukkan email → terima kode 6 digit di email → masukkan kode itu untuk mengaktifkan akun.
3. Login → pilih layanan/paket → isi tanggal, lokasi, dan catatan acara → kirim pesanan.
4. Pesanan muncul dengan status **Menunggu konfirmasi**. Tunggu staf memproses.
5. Setelah dikonfirmasi, upload bukti pembayaran (transfer/QRIS/tunai) di halaman detail pesanan.
6. Staf memverifikasi bukti → status pembayaran menjadi terverifikasi.
7. Acara selesai → unduh invoice (tagihan resmi) dari halaman pesanan → boleh menulis ulasan.

**Sebagai PIC kampus:**

1. Daftar akun dengan mengisi **nama kampus** dan mengunggah **surat rekomendasi**.
2. Login → memesan layanan seperti pelanggan biasa.
3. Bisa juga mengajukan **peminjaman barang inventaris** (misalnya properti pentas) → statusnya menunggu persetujuan staf.
4. Melihat daftar peminjaman kampus dan memantau statusnya (disetujui → sedang dipinjam → dikembalikan).

**Sebagai staf BKMM (admin):**

1. Login → masuk panel **`/kelola/`**.
2. Melihat **dashboard** (ringkasan angka penting: pesanan baru, pembayaran menunggu verifikasi, dan sebagainya).
3. Mengonfirmasi/menolak pesanan, memverifikasi pembayaran, mengatur jadwal seniman, mengelola inventaris, menyetujui peminjaman kampus, mengunggah galeri, dan membuat laporan.
4. Mengelola pengguna (khusus untuk superadmin/admin level tertentu).

---

## BAB II — Teknologi dan Lingkungan Pengembangan

### 2.1 Teknologi yang Dipakai — dan artinya apa

Tabel ini tidak hanya menyebut teknologinya, tapi juga menjelaskan **fungsinya dengan bahasa biasa**:

| Teknologi | Bukti (file) | Fungsi di Proyek | Artinya sederhana |
|---|---|---|---|
| Python | `manage.py`, `requirements.txt`, `*.py` | Bahasa backend utama | Bahasa pemrograman yang dipakai menulis seluruh logika sistem |
| Django 6.1.3 | `requirements.txt`, `config/settings.py` | Framework web, ORM, template engine, admin, auth | Kerangka kerja siap pakai untuk aplikasi web — login, database, dan halaman web tinggal disusun |
| Django REST Framework 3.18.3 | `requirements.txt`, `config/settings.py`, `*/views.py` | REST API, serializer, viewset, token auth | Perkakas untuk membuat API (pintu data JSON untuk aplikasi lain) dengan rapi dan aman |
| DRF Token Auth | `config/settings.py`, `accounts/views.py` | Autentikasi token API | Sistem "kartu akses" berupa token: aplikasi lain wajib membawa token setelah login |
| django-cors-headers 4.9.0 | `requirements.txt`, `config/settings.py` | CORS untuk origin frontend lokal | Mengizinkan halaman web lain (misalnya server frontend terpisah) mengakses API LAREH dengan aman |
| Pillow 13.0.0 | `requirements.txt`, model `ImageField` | Pemrosesan/upload image field | Perpustakaan untuk memproses gambar yang diupload (foto profil, bukti bayar, galeri) |
| WhiteNoise 6.11.0 | `requirements.txt`, `config/settings.py` | Serving static files di production | Menyajikan file CSS/JS/gambar ke browser secara efisien saat aplikasi sudah online |
| WeasyPrint 70.0 | `requirements.txt`, `pages/views_invoice.py` | Render HTML ke PDF invoice | Mengubah halaman invoice (HTML) menjadi file PDF yang bisa diunduh/dicetak |
| SQLite3 | `config/settings.py`, `db.sqlite3` | Database default | Database berbentuk satu file — praktis untuk proyek skala ini, tanpa perlu instal server database terpisah |
| Django Templates (HTML) | `templates/` | Rendering UI server-side | Kerangka tampilan halaman yang diisi data lalu dikirim ke browser |
| Bootstrap 5.3.3 (bundled) | `static/js/script.js`, `static/css/style.css`, kelas di template | Komponen UI responsif | Kumpulan siap pakai untuk tombol, form, tabel, dan tampilan rapi di HP/laptop |
| Bootstrap Icons | `static/css/style.css`, `static/css/fonts/*` | Ikon UI | Kumpulan ikon (tombol gambar kecil) yang dipakai di seluruh halaman |
| JavaScript vanilla (custom) | bagian bawah `static/js/script.js` | Toggle sidebar/loading, validasi form, lightbox galeri | Logika di browser: menyembunyikan layar loading, membuka/menutup menu di HP, memvalidasi form sebelum dikirim |
| CSS custom | `static/css/style.css`, `static/css/lareh-theme.css` | Styling layout dan tema | Menentukan warna, ukuran huruf, dan tampilan khas LAREH (maroon & emas) |
| Markdown | `requirements.txt` (`markdown==3.11.4`), `pages/views_auth.py` | Render Terms and Conditions.md ke HTML | Mengubah file teks Syarat & Ketentuan menjadi halaman web |
| SMTP Email | `config/settings.py`, `accounts/services.py` | Pengiriman OTP email | Layanan email yang dipakai mengirim kode verifikasi 6 digit ke email pengguna |

### 2.2 Lingkungan dan Tools

- **Virtual environment** (`.venv/`): "kotak terisolasi" berisi installan Python khusus proyek ini, supaya tidak bentrok dengan proyek lain. Ada di lokal dan tidak ikut dihitung sebagai source code.
- **Git repository**: ada (`.git/`, `.gitignore`) — dipakai untuk menyimpan riwayat perubahan kode.
- **Postman**: ada konfigurasi workspace-nya (`.postman/`, `postman/`) — Postman adalah aplikasi untuk mencoba-coba API.
- **Dokumentasi deployment**: `docs/deploy-pythonanywhere.md` (panduan meng-online-kan aplikasi).

### 2.3 Teknologi yang Tidak Terbukti Dipakai

Supaya tidak salah paham, ini yang **tidak** dipakai di proyek ini:

- **Framework frontend SPA (React/Vue)** — tidak ada. Semua halaman dibuat oleh server (server-rendered), bukan aplikasi satu halaman di browser.
- **Database selain SQLite** — tidak dikonfigurasi. Baru memakai SQLite bawaan.
- **Payment gateway eksternal (misalnya Midtrans/Xendit)** — tidak ada. Pembayaran masih manual: transfer/QRIS lalu upload bukti.
- **Model AI/ML terlatih** — tidak ada. Analisis sentimen ulasan memakai kamus kata biasa (`bookings/sentiment.py`), bukan model kecerdasan buatan.

---

## BAB III — Struktur Direktori Proyek

### 3.1 Struktur Folder (Aktual, ringkas)

```text
web-bkmm/
├── .postman/                  # Konfigurasi workspace Postman lokal
├── accounts/                  # Pengaturan akun, profil, kode OTP, login API, hak akses
│   ├── management/commands/   # Perintah khusus: seed_demo_users, send_test_email
│   └── migrations/
├── bookings/                  # Pesanan (booking), riwayat status, ulasan, sentimen
│   └── migrations/
├── config/                    # Pengaturan utama Django (settings/urls/asgi/wsgi)
├── docs/                      # Dokumentasi proyek + buku panduan ini
│   ├── guidebook/             # Hasil audit & buku panduan
│   └── legal/
├── galleries/                 # Galeri album & foto kegiatan
│   └── migrations/
├── inventory/                 # Barang inventaris, reservasi, peminjaman antar kampus
│   ├── management/commands/   # seed_inventory_catalog
│   └── migrations/
├── media/                     # File hasil upload (bukti bayar, foto, surat, laporan)
├── packages/                  # Paket layanan dan isi paketnya
│   └── migrations/
├── pages/                     # Semua halaman web (login, customer, panel kelola, invoice)
├── payments/                  # Pembayaran
│   └── migrations/
├── postman/                   # Konfigurasi Postman global
├── reports/                   # Laporan operasional
│   └── migrations/
├── schedules/                 # Kelompok seniman, anggota, jadwal
│   └── migrations/
├── services/                  # Kategori layanan dan daftar layanan
│   └── migrations/
├── static/                    # Aset tampilan (CSS, JS, font)
│   ├── css/                   # style.css, lareh-theme.css, fonts/
│   └── js/                    # script.js
├── staticfiles/               # Hasil collectstatic (hasil kumpulan aset, bukan kode utama)
├── templates/                 # Kerangka tampilan halaman
│   ├── auth/                  # login, register, lupa password
│   ├── customer/              # katalog, pesanan, profil, galeri, peminjaman
│   ├── invoices/              # tampilan invoice
│   ├── kelola/                # panel staf
│   └── pages/                 # syarat & ketentuan, dll.
├── .env                       # Pengaturan rahasia lokal (jangan dibagikan)
├── .env.example               # Contoh isi .env
├── .gitignore
├── contributing.md
├── copyright.md
├── db.sqlite3                 # File database lokal
├── ERD.mmd                    # Diagram relasi database (referensi lama)
├── LICENSE
├── manage.py                  # Tombol perintah utama Django
├── README.md
├── requirements.txt           # Daftar library yang harus dipasang
├── sistemflow.mmd             # Diagram alur sistem (referensi lama)
└── Terms and Conditions.md    # Syarat & ketentuan
```

### 3.2 Penjelasan Folder Penting — apa gunanya, dengan bahasa biasa

| Folder | Fungsi | Isi Utama | Hubungan dengan bagian lain |
|---|---|---|---|
| `config/` | "Pengaturan utama" seluruh aplikasi | `settings.py` (pengaturan), `urls.py` (peta alamat), `asgi.py`/`wsgi.py` (pintu masuk server) | Mendaftarkan semua modul, database, email, dan alamat URL |
| `accounts/` | Identitas & keamanan pengguna | Model user/profil/OTP/audit, API login, hak akses, perintah bantu | Dipakai hampir semua modul karena setiap data terhubung ke pengguna |
| `services/` | Daftar layanan | Kategori layanan & layanan | Dipakai oleh paket, booking, dan halaman katalog |
| `packages/` | Paket bundel layanan | Paket & isi paketnya | Dipakai oleh booking dan halaman katalog |
| `bookings/` | Inti transaksi: pesanan | Pesanan, isi pesanan, riwayat status, ulasan | Dipakai pembayaran, jadwal, galeri, dan halaman pesanan |
| `schedules/` | Penjadwalan | Kelompok seniman, anggota, jadwal | Terkait booking dan pengguna |
| `inventory/` | Barang & peminjaman | Kategori/item, reservasi untuk booking, peminjaman kampus | Terkait booking, PIC kampus, dan panel staf |
| `payments/` | Pembayaran | Data pembayaran + verifikasinya | Terkait booking dan staf verifikator |
| `galleries/` | Dokumentasi kegiatan | Album & foto | Terkait booking/pengguna |
| `reports/` | Arsip laporan | Model laporan | Dipakai panel kelola laporan |
| `pages/` | Semua halaman web | views auth/customer/kelola/invoice, decorator, helper | Penghubung: mengambil data dari semua modul lalu menampilkannya |
| `templates/` | Tampilan HTML | base + auth + customer + kelola + invoice + terms | Dirender oleh views di `pages` |
| `static/` | Aset tampilan | CSS, JS, font | Dimuat oleh `templates/base.html` |
| `media/` | File hasil upload | bukti bayar, foto, surat, file laporan | Terisi saat pengguna mengunggah sesuatu |
| `docs/` | Dokumentasi | QA, deploy, changelog, buku panduan | Referensi tim |

### 3.3 Kalau mau ubah sesuatu, buka folder mana?

Peta cepat untuk pemula:

| Ingin mengubah... | Buka ini |
|---|---|
| Warna, font, tampilan | `static/css/lareh-theme.css` dan `static/css/style.css` |
| Isi halaman (teks/tata letak) | `templates/...` |
| Logika satu halaman (mis. cara booking) | `pages/views_customer.py` / `pages/views_kelola.py` |
| Data yang disimpan (tambah kolom tabel) | `modul_terkait/models.py` lalu jalankan migrasi |
| Alamat URL (mis. `/catalog/` jadi `/katalog/`) | `pages/urls.py` |
| Cara login/OTP/hak akses | `accounts/services.py`, `accounts/views.py`, `pages/decorators.py` |
| Perilaku tombol/animasi di browser | `static/js/script.js` |
| Pengaturan email/database/rahasia | `config/settings.py` dan file `.env` |

---

## BAB IV — Inventarisasi dan Statistik File

### 4.1 Ruang Lingkup Hitung

Audit otomatis mengecualikan `.venv/`, `.git/`, `__pycache__/`, dan `staticfiles/`. Statistik di bawah memakai **baseline 215 file** yang ada sebelum output guidebook dibuat; **8 file hasil audit** di `docs/guidebook/` dicatat terpisah, sehingga total workspace saat ini adalah **223 file** pada **49 folder**.

### 4.2 Statistik Berdasarkan Ekstensi

| Ekstensi | Jenis File | Jumlah | Keterangan |
|---|---|---:|---|
| `.py` | Python | 145 | Logika sistem (120 file biasa + 25 file migrasi) |
| `.html` | HTML | 31 | Kerangka tampilan halaman |
| `.md` | Markdown | 12 | Dokumen teks |
| `.jpg` | Gambar | 12 | Foto (galeri/laporan/upload) |
| `.css` | CSS | 2 | `style.css` (utama) + `lareh-theme.css` (tema) |
| `.js` | JavaScript | 1 | `script.js` (logika di browser) |
| `.mmd` | Mermaid | 2 | Diagram ERD & alur sistem |
| `.yaml` | YAML | 2 | Konfigurasi Postman |
| `.txt` | Text | 1 | `requirements.txt` (daftar library) |
| `.sqlite3` | SQLite DB | 1 | Database lokal |
| `.woff/.woff2` | Font | 2 | Font ikon Bootstrap |
| `.example` | Env example | 1 | `.env.example` (contoh pengaturan) |
| (tanpa ekstensi) | Lainnya | 3 | `LICENSE`, `.gitignore`, `.env` |

\*Catatan: parser nama file menghitung file yang namanya diawali titik (seperti `.env`) sebagai tanpa ekstensi; sebenarnya keduanya adalah file konfigurasi.

### 4.3 Ringkasan Angka

| Metrik | Nilai |
|---|---:|
| Total file baseline diaudit | 215 |
| Total file output buku panduan (`docs/guidebook/`) | 8 |
| Total file workspace (baseline + guidebook) | 223 |
| Total folder diaudit | 49 |
| Total file Python biasa (tanpa migrasi) | 120 |
| Total file migrasi Python | 25 |
| Total template HTML | 31 |
| Total file dokumentasi (.md/.mmd) | 14 |
| Total file konfigurasi utama | 6 |
| Total aset tampilan (`static/`) | 5 |
| Total file upload (`media/`) | 6 |
| Total file database lokal | 1 |

**Cara membaca angka ini:** sekitar 2/3 isi proyek adalah kode Python (otak sistem), sisanya tampilan HTML/CSS/JS dan dokumen. Jumlah file migrasi (25) menunjukkan struktur database sudah berkembang beberapa kali sejak awal.

### 4.4 Distribusi Kode Python (tanpa migrasi)

| Area | Jumlah |
|---|---:|
| `accounts` | 17 |
| `inventory` | 13 |
| `pages` | 13 |
| `bookings` | 11 |
| `galleries` | 10 |
| `packages` | 10 |
| `payments` | 10 |
| `reports` | 10 |
| `schedules` | 10 |
| `services` | 10 |
| `config` | 5 |
| `manage.py` | 1 |

**Artinya:** `accounts` (akun & keamanan) adalah bagian terbesar karena harus mengurus OTP, profil, dan audit. `pages` juga besar karena semua halaman web dikumpulkan di sana.

---

## BAB V — Katalog File Source Code

> Katalog lengkap path-per-path ada di `docs/guidebook/LAREH_Project_File_Inventory.md`. Bagian ini merangkum file-file penting beserta penjelasan fungsinya.

### 5.1 Backend Python (Inti)

| Path | Fungsi Utama | Komponen Penting |
|---|---|---|
| `manage.py` | Tombol perintah utama Django | Dipakai menjalankan server, migrasi, test, dll. |
| `config/settings.py` | Pengaturan global | Membaca file `.env`, daftar modul, database, email, static/media, keamanan |
| `config/urls.py` | Peta alamat utama | Mengarahkan `/` ke halaman web, `/admin/` ke admin, `/api/*` ke API tiap modul |
| `config/wsgi.py` / `config/asgi.py` | Pintu masuk server | Dipakai server web (mis. PythonAnywhere) untuk menyalakan aplikasi |
| `accounts/models.py` | Bentuk data akun & keamanan | `Role`, `UserManager`, `User`, `UserProfile`, `EmailOTPChallenge`, `SecurityAuditLog` |
| `accounts/services.py` | Logika login/OTP | Membuat user, membuat/memeriksa OTP, token reset, kirim email OTP, catat audit |
| `accounts/views.py` | API auth & kelola user | Register/verify/resend OTP, lupa/reset password, login/logout/me/ganti password, kelola user |
| `accounts/urls.py` | Alamat API auth | Semua endpoint `/api/auth/...` |
| `accounts/permissions.py` | Hak akses berbasis peran | `IsSuperAdmin`, `IsAdminBkmm`, `IsAdminLevel`, `IsClient`, `IsPicKampus`, `IsCustomerLevel` |
| `services/models.py` | Data layanan | `ServiceCategory`, `Service` |
| `packages/models.py` | Data paket | `ServicePackage`, `PackageItem` |
| `bookings/models.py` | Data pesanan & ulasan | `Booking`, `BookingItem`, `BookingStatusHistory`, `Review`, `BookingStatus` |
| `bookings/sentiment.py` | Analisis sentimen ulasan | Memecah teks, menilai positif/negatif dari kamus kata, memperhitungkan negasi |
| `schedules/models.py` | Data jadwal | `ArtistGroup`, `GroupMember`, `Schedule` |
| `inventory/models.py` | Data inventaris & peminjaman | `InventoryCategory`, `InventoryItem`, `InventoryReservation`, `CampusLoan` |
| `payments/models.py` | Data pembayaran | `Payment` + pilihan jenis/metode/status |
| `galleries/models.py` | Data galeri | `GalleryAlbum`, `GalleryImage` |
| `reports/models.py` | Data laporan | `Report`, `ReportType` |
| `pages/decorators.py` | Penjaga halaman | Fungsi yang memastikan hanya peran tertentu boleh membuka halaman tertentu |
| `pages/helpers.py` | Fungsi bantu | `home_for` (arahkan sesuai peran), `is_safe_next` (cegah redirect berbahaya) |
| `pages/views_auth.py` | Halaman beranda & login | home, login, logout, register, verifikasi OTP, lupa/reset password, syarat & ketentuan |
| `pages/views_customer.py` | Halaman pelanggan/PIC | katalog, booking, daftar pesanan, detail, ulasan, profil, galeri, peminjaman kampus |
| `pages/views_kelola.py` | Panel staf | dashboard, layanan, paket, pesanan, jadwal, inventaris, pembayaran, galeri, laporan, pengguna, ulasan |
| `pages/views_invoice.py` | Invoice | Unduh/cetak invoice dari sebuah pesanan |
| `pages/urls.py` | Peta alamat halaman web | Semua rute `/...` dan `/kelola/...` |

### 5.2 Template HTML (tampilan halaman)

- `templates/base.html` — kerangka utama: sidebar menu, bar atas, area isi halaman, footer, dan pesan notifikasi. Semua halaman "mewarisi" kerangka ini supaya tampilannya konsisten.
- `templates/home.html` — halaman depan (landing page).
- `templates/auth/*.html` — login, register, verifikasi OTP, lupa/reset password.
- `templates/customer/*.html` — katalog, booking, pesanan & detail, profil, galeri, peminjaman/inventaris kampus.
- `templates/kelola/*.html` — dashboard dan semua halaman pengelolaan staf.
- `templates/invoices/invoice.html` — tampilan tagihan/invoice.
- `templates/pages/terms.html` — syarat & ketentuan.

### 5.3 CSS dan JavaScript (tampilan & perilaku)

- `static/css/style.css` — file gaya utama; berisi gabungan gaya dasar (termasuk Bootstrap) dan gaya aplikasi. Ukurannya besar, jadi edit dengan hati-hati.
- `static/css/lareh-theme.css` — identitas visual LAREH: warna maroon `#8F1D2C`, emas `#C5A15A`, latar ivory, serta gaya hero/sidebar/tombol/form/tabel.
- `static/js/script.js` — berisi dua hal: (1) pustaka Bootstrap bawaan, (2) script buatan sendiri: menyembunyikan layar loading, membuka/menutup sidebar di HP, notifikasi yang menghilang sendiri, validasi form booking, validasi register (cocokkan password, syarat PIC kampus), dan galeri foto (lightbox).

### 5.4 Dokumentasi

- `README.md`, `contributing.md`, `copyright.md`, `Terms and Conditions.md`.
- `docs/deploy-pythonanywhere.md`, `docs/qa-testing-guide.md`, `docs/qa-checklist-lengkap.md`, `docs/step.md`, `docs/changelog.md`, `docs/rekomendasi-model-ai.md`, `docs/legal/*`.
- Diagram: `ERD.mmd` (relasi database), `sistemflow.mmd` (alur sistem).
- Hasil audit ini: `docs/guidebook/*`.

---

## BAB VI — Arsitektur Sistem

### 6.1 Arsitektur Umum

LAREH memakai **arsitektur monolitik** — artinya semua bagian (halaman web, API, logika, database) dikumpulkan dalam satu proyek Django yang besar dan saling terhubung, bukan dipecah jadi banyak layanan kecil.

Keuntungannya: sederhana, mudah dijalankan, dan mudah dipahami tim kecil. Kekurangannya: kalau proyek makin besar, file-file besar (terutama `script.js` dan `style.css`) perlu dirapikan.

### 6.2 Dari klik pengguna sampai halaman muncul

Inilah yang terjadi setiap kali seseorang memakai LAREH, diceritakan tanpa jargon:

1. **Pengguna menekan tombol / membuka alamat** di browser (contoh: menekan menu "Pesanan Saya").
2. **Browser mengirim permintaan** ke server, misalnya `GET /orders/`.
3. **`config/urls.py`** bertugas sebagai "penerjemah alamat" — ia meneruskan permintaan ke `pages/urls.py`.
4. **`pages/urls.py`** menemukan alamat `/orders/` cocok dengan fungsi `order_list`, lalu memanggil fungsi itu.
5. **Fungsi view** (`pages/views_customer.py`) memeriksa: siapa yang login? Apa perannya? Lalu mengambil data pesanan dari database.
6. **Database** (SQLite) mengembalikan baris-baris data yang diminta.
7. **View menyusun konteks data** lalu meminta template `customer/orders.html` untuk dirender (diisi datanya).
8. **Browser menerima HTML** lengkap beserta CSS/JS-nya, lalu menampilkan halaman.

Untuk **API** (`/api/*`), langkahnya serupa, tetapi yang mengurus adalah Django REST Framework, dan yang dikembalikan bukan halaman HTML melainkan **data JSON** (teks terstruktur yang mudah dibaca aplikasi lain).

### 6.3 Lapisan-lapisan dalam sistem

| Lapisan | Tugas | Contoh file |
|---|---|---|
| 1. Tampilan (Presentation) | Yang dilihat pengguna | `templates/`, `static/` |
| 2. Peta alamat (Routing) | Meneruskan alamat ke fungsi yang tepat | `config/urls.py`, `pages/urls.py` |
| 3. Pengendali (Controller) | Menerima permintaan, memanggil data, memilih template | `pages/views_*.py`, `*/views.py` |
| 4. Logika bisnis | Aturan main: OTP, sentimen, dsb. | `accounts/services.py`, `bookings/sentiment.py` |
| 5. Model data | Bentuk data yang disimpan | `*/models.py` + migrasi |
| 6. Penyimpanan | Tempat data & file tinggal | `db.sqlite3`, `media/` |

### 6.4 Keamanan dan Hak Akses

- **Akun khusus:** model pengguna memakai `accounts.User` (bukan user bawaan Django), karena ada peran (role) tambahan.
- **Halaman web** memakai *session* — artinya server mengingat siapa yang login melalui "cookie sesi" di browser.
- **API** memakai *token* — aplikasi lain mengirim token akses di setiap permintaan.
- **Penjaga peran:** fungsi pembatas di `pages/decorators.py` untuk halaman, dan permission di `accounts/permissions.py` untuk API.
- **OTP email:** kode verifikasi disimpan dalam bentuk "hash" (sudah dikunci/diacak), bukan kode asli; ada batas waktu 5 menit, maksimal 5 kali salah, dan sekali pakai. Password reset memakai token sekali pakai yang berlaku 10 menit.
- **Riwayat keamanan:** aktivitas penting (login, kirim OTP, ganti password, dll.) dicatat di `SecurityAuditLog`.

### 6.5 Diagram

Diagram arsitektur lengkap: `docs/guidebook/LAREH_System_Architecture.mmd`.

Alur ringkas dalam bentuk diagram:

```mermaid
flowchart LR
    A[Browser] --> B[config/urls.py]
    B --> C[pages.urls / app.urls]
    C --> D[View / ViewSet]
    D --> E[Service/Serializer/Decorator]
    E --> F[(SQLite ORM)]
    D --> G[Template HTML]
    G --> H[CSS/JS Static]
    D --> I[Media Storage]
```

### 6.6 Alur satu permintaan halaman web

```mermaid
sequenceDiagram
    participant U as User Browser
    participant URL as Django URLConf
    participant V as pages view
    participant M as Model/ORM
    participant DB as SQLite
    participant T as Template
    U->>URL: GET/POST /orders/
    URL->>V: dispatch view
    V->>M: query/save
    M->>DB: SQL
    DB-->>M: rows
    M-->>V: objects
    V->>T: render(context)
    T-->>U: HTML response
```

### 6.7 Alur autentikasi (ringkas)

```mermaid
flowchart TD
    A[Form register] --> B[Akun dibuat nonaktif + OTP dikirim]
    B --> C[Email berisi kode 6 digit]
    C --> D[User memasukkan OTP]
    D --> E[Akun aktif - bisa login]
    E --> F[Login dengan password]
    F --> G{Peran pengguna}
    G -->|staf| H[Panel /kelola/]
    G -->|customer/PIC| I[Katalog /catalog/]
    F --> J[Lupa password: minta OTP]
    J --> K[Verifikasi OTP - dapat token reset]
    K --> L[Masukkan password baru]
```

---

## BAB VII — Database dan Model Data

### 7.1 Database itu seperti apa?

Bayangkan database sebagai **kumpulan tabel mirip Excel** di dalam satu file (`db.sqlite3`). Tiap tabel menyimpan satu jenis data — misalnya tabel `bookings` menyimpan semua pesanan, tabel `payments` menyimpan semua pembayaran. Antar tabel saling terhubung: satu pesanan bisa punya beberapa baris di tabel pembayaran.

**Model** dalam Django adalah "cara menulis" tabel itu dalam bahasa Python: kita menulis satu kelas Python, lalu Django membuatkan tabelnya secara otomatis. Kita tidak perlu menulis bahasa SQL manual.

### 7.2 Daftar tabel dalam sistem

| Modul | Tabel (Model) | Isinya (bahasa biasa) |
|---|---|---|
| accounts | `User` | Data akun: nama, email, password, peran (role) |
| accounts | `UserProfile` | Data tambahan profil: no. HP, alamat, tanggal lahir, nama kampus, surat rekomendasi, status disetujui/tidak |
| accounts | `EmailOTPChallenge` | Catatan kode OTP yang pernah dikirim (registrasi & reset password) |
| accounts | `SecurityAuditLog` | Catatan aktivitas keamanan (login, kirim OTP, dll.) |
| services | `ServiceCategory` | Kategori layanan (mis. "Kesenian", "Pernikahan") |
| services | `Service` | Daftar layanan beserta harga dan deskripsinya |
| packages | `ServicePackage` | Paket bundel (kumpulan layanan yang dijual satu paket) |
| packages | `PackageItem` | Isi dari sebuah paket (layanan mana saja di dalamnya) |
| bookings | `Booking` | Satu pesanan: kode pesanan, status, tanggal & lokasi acara, total harga, catatan |
| bookings | `BookingItem` | Isi pesanan (bisa berupa layanan ATAU paket — salah satunya saja) |
| bookings | `BookingStatusHistory` | Riwayat perubahan status pesanan (siapa ubah, kapan, jadi apa) |
| bookings | `Review` | Ulasan pelanggan + rating + hasil analisis sentimen |
| schedules | `ArtistGroup` | Kelompok seniman |
| schedules | `GroupMember` | Anggota sebuah kelompok seniman |
| schedules | `Schedule` | Jadwal kegiatan/pentas yang terkait pesanan |
| inventory | `InventoryCategory` | Kategori barang (mis. "Properti", "Sound") |
| inventory | `InventoryItem` | Satu barang inventaris + kondisinya (baik/rusak/maintenance) |
| inventory | `InventoryReservation` | Reservasi barang untuk sebuah pesanan |
| inventory | `CampusLoan` | Pengajuan peminjaman barang antar kampus + statusnya |
| payments | `Payment` | Satu pembayaran: kode, jumlah, jenis (DP/pelunasan), metode, status, foto bukti |
| galleries | `GalleryAlbum` | Album foto kegiatan |
| galleries | `GalleryImage` | Foto-foto di dalam album |
| reports | `Report` | Arsip laporan: jenis, periode, ringkasan, file hasil, pembuat |

### 7.3 Detail model kunci (yang paling sering disentuh)

#### `accounts.User` — akun pengguna
- Punya: nama pengguna, email (unik — tidak boleh sama), peran, password yang sudah dienkripsi, dan status aktif/tidak.
- Peran yang tersedia: `superadmin`, `admin_bkmm`, `client`, `pic_kampus`.
- Saat disimpan, sistem otomatis menyesuaikan bendera `is_staff`/`is_superuser` sesuai peran — jadi tidak ada peran yang "setengah aktif".

#### `accounts.UserProfile` — profil tambahan
- Terhubung satu-satu ke setiap `User` (satu akun = satu profil).
- Isi: no. HP, alamat, tanggal lahir, nama kampus, file surat rekomendasi PDF, dan status `is_approved`.
- Aturan: PIC kampus wajib mengisi nama kampus.

#### `accounts.EmailOTPChallenge` — catatan OTP
- Menyimpan: tujuan (registrasi/reset), kode yang **sudah di-hash** (tidak disimpan angka aslinya), jumlah percobaan, waktu kadaluarsa, dan token reset.

#### `bookings.Booking` — pesanan
- Terhubung ke pelanggan (hanya boleh peran client/pic_kampus).
- Punya: kode pesanan (unik), status, waktu & lokasi acara, total harga, catatan, dan waktu dibuat.
- Setiap perubahan status dicatat ke `BookingStatusHistory` — jadi riwayatnya tidak pernah hilang.

#### `inventory.CampusLoan` — peminjaman kampus
- Terhubung ke: peminjam (user), barang yang dipinjam, dan staf yang menyetujui (boleh kosong).
- Status: menunggu → disetujui/ditolak → sedang dipinjam → dikembalikan (atau dibatalkan).
- Menyimpan juga: tanggal pinjam/kembali, keperluan, file surat, dan catatan admin.

#### `payments.Payment` — pembayaran
- Terhubung ke pesanan dan staf verifikator.
- Punya: kode pembayaran, jumlah, jenis (DP/pelunasan), metode (transfer/tunai/QRIS/e-wallet), status, foto bukti, dan waktu bayar/verifikasi.

### 7.4 ERD (diagram relasi)

Lihat `docs/guidebook/LAREH_Database_ERD.mmd` (disusun dari model aktual). Untuk referensi historis proyek ada juga `ERD.mmd` di root.

### 7.5 Migrasi — bagaimana struktur database berubah

Setiap kali bentuk tabel berubah, Django membuat file **migrasi** (`*/migrations/0001_*.py`, `0002_*.py`, ...). Migrasi ini seperti "catatan perubahan" yang bisa dijalankan ulang, sehingga database siapa pun bisa disamakan bentuknya.

Contoh evolusi yang terlihat: accounts sampai migrasi 0003, bookings 0003, inventory 0004 — menunjukkan penambahan fitur OTP, approval PIC, pemilik inventaris, surat peminjaman, serta rating/sentimen ulasan.

### 7.6 Catatan perbedaan ERD vs implementasi

- `ERD.mmd` di root adalah dokumen referensi lama; yang jadi acuan adalah model aktual di `*/models.py`.
- `CampusLoan` sudah ada di model dan halaman web, tetapi **belum** diekspos sebagai API.
- Beberapa desain disederhanakan, misalnya profil semua peran memakai satu tabel `UserProfile`.

---

## BAB VIII — Pemetaan Fitur dan Lokasi Kode

Pemetaan lengkap **50 fitur/aksi dalam 12 area fungsional** (template HTML, JavaScript, Python, model, URL/API) ada di: **`docs/guidebook/LAREH_Feature_Code_Mapping.md`**.

### 8.1 Ringkasan Modul

| Modul | Status | Lokasi Utama |
|---|---|---|
| Auth & OTP | Ada | `accounts/*`, `pages/views_auth.py`, `templates/auth/*` |
| Profil | Ada | `pages/views_customer.py:profile`, `templates/customer/profile.html` |
| Katalog/layanan/paket | Ada | `services/*`, `packages/*`, `pages/views_customer.py:catalog`, `pages/views_kelola.py` |
| Booking | Ada | `bookings/*`, `pages/views_customer.py`, `pages/views_kelola.py` |
| Jadwal/grup seniman | Ada | `schedules/*`, `pages/views_kelola.py:schedules` |
| Inventaris/reservasi | Ada | `inventory/*`, `pages/views_kelola.py:inventory` |
| Peminjaman antar kampus | Ada di web & model; API khusus belum ada | `inventory/models.py:CampusLoan`, `pages/views_customer.py:campus_loans*`, `pages/views_kelola.py:campus_loans` |
| Pembayaran + verifikasi | Ada | `payments/*`, `pages/views_customer.py:order_detail`, `pages/views_kelola.py:payments` |
| Invoice | Ada | `pages/views_invoice.py`, `templates/invoices/invoice.html` |
| Galeri | Ada | `galleries/*`, `pages/views_customer.py:galeri*`, `pages/views_kelola.py:galleries` |
| Laporan/dashboard | Ada | `reports/*`, `pages/views_kelola.py:dashboard/reports` |
| Ulasan + sentimen | Ada (berbasis kamus kata) | `bookings/models.py:Review`, `bookings/sentiment.py`, `pages/views_customer.py:review_submit` |
| Manajemen user | Ada | `accounts/views.py:AdminUserViewSet`, `pages/views_kelola.py:users` |

### 8.2 Contoh alur ujung-ke-ujung

#### Contoh 1: Peminjaman antar kampus

1. PIC login → membuka `/peminjaman-kampus/`.
2. Mengisi form (barang, tanggal, keperluan) → sistem membuat catatan `CampusLoan` dengan status **menunggu persetujuan**.
3. Data muncul di daftar peminjaman milik PIC.
4. Staf membuka `/kelola/peminjaman-kampus/` untuk menyetujui/menolak.
5. Status berubah → PIC melihat pembaruan di halaman yang sama.

#### Contoh 2: Pesanan sampai bayar

1. Customer membuka katalog → memilih layanan/paket → mengisi tanggal, lokasi, catatan → mengirim pesanan.
2. Pesanan tercatat dengan kode unik dan status **menunggu konfirmasi**, lengkap dengan riwayat status.
3. Staf membuka `/kelola/pesanan/` → menekan konfirmasi (atau menolak).
4. Setelah dikonfirmasi, customer membuka detail pesanan → **upload bukti pembayaran**.
5. Staf membuka `/kelola/pembayaran/` → memverifikasi bukti → status pembayaran menjadi **terverifikasi** (atau ditolak, lalu customer upload ulang).
6. Setelah acara selesai, customer bisa **mengunduh invoice** dan **menulis ulasan**; ulasan otomatis dianalisis sentimennya.

#### Contoh 3: Mendaftar akun baru

1. Pengguna membuka `/register/` → mengisi data (PIC kampus juga wajib isi nama kampus + unggah surat rekomendasi).
2. Akun dibuat dalam keadaan **belum aktif**, lalu sistem mengirim kode 6 digit ke email.
3. Pengguna membuka `/register/verify/` → memasukkan kode → akun **aktif**.
4. Kode ini berlaku 5 menit, maksimal 5 kali salah, dan hanya bisa dipakai sekali. Kalau belum sempat, ada tombol kirim ulang (jeda 60 detik).

---

## BAB IX — Sistem Pengguna dan Role

### 9.1 Peran (role) yang ada

Didefinisikan di `accounts/models.py:Role`:

| Peran | Arti |
|---|---|
| `superadmin` | Pemilik/pengelola tertinggi — semua akses, termasuk membuat admin |
| `admin_bkmm` | Staf BKMM — mengurus operasional harian di panel kelola |
| `client` | Pelanggan umum — melihat katalog, memesan, bayar, ulasan |
| `pic_kampus` | Perwakilan kampus — seperti client, plus fitur peminjaman inventaris antar kampus |

### 9.2 Hak akses tiap peran

| Peran | Halaman yang bisa dibuka | Bisa masuk panel kelola? | Catatan |
|---|---|---|---|
| Superadmin | Semua area staf | Ya | Termasuk aksi khusus superadmin (mis. membuat admin baru) |
| Admin BKMM | Area staf | Ya | Mengelola operasional; pembuatan user baru khusus superadmin |
| Client | Katalog, booking, pesanan, profil, galeri | Tidak — dialihkan | Tidak bisa melihat panel staf |
| PIC Kampus | Sama seperti client + peminjaman & inventaris kampus | Tidak — dialihkan | Registrasi butuh nama kampus + surat rekomendasi |

### 9.3 Bagaimana pembatasan ini dijalankan

- **Di halaman web:** fungsi "penjaga" di `pages/decorators.py` — ada penjaga khusus login, khusus pelanggan, khusus PIC kampus, khusus staf, dan khusus superadmin. Kalau peran tidak cocok, pengguna dialihkan ke halaman yang sesuai perannya.
- **Di API:** daftar permission di `accounts/permissions.py` dipasang di tiap viewset.
- **Keamanan redirect:** `pages/helpers.py:is_safe_next` memastikan setelah login, pengguna hanya dialihkan ke halaman di dalam situs ini (bukan ke situs luar).

### 9.4 Matriks ringkas

| Fitur | Superadmin | Admin BKMM | Client | PIC Kampus |
|---|:---:|:---:|:---:|:---:|
| Login/Profil | ✓ | ✓ | ✓ | ✓ |
| Katalog/Booking/Order sendiri | ✓ | ✓ | ✓ | ✓ |
| Peminjaman antar kampus | dari panel kelola | dari panel kelola | ✗ | ✓ |
| Panel kelola `/kelola/*` | ✓ | ✓ | ✗ | ✗ |
| Kelola pengguna | ✓ | ✓ (terbatas) | ✗ | ✗ |

*Catatan:* rincian hak akses API per endpoint mengikuti pengaturan permission masing-masing view; untuk keyakinan penuh, uji endpoint satu per satu.

---

## BAB X — Alur Bisnis Sistem

Bagian ini menjelaskan "perjalanan" tiap proses bisnis dari awal sampai akhir, langkah demi langkah, beserta status yang mungkin muncul.

### 10.1 Registrasi + OTP

1. Pengguna membuka `/register/` dan mengisi form.
2. Sistem memeriksa data → akun dibuat **belum aktif** → kode OTP 6 digit dikirim ke email.
3. Pengguna membuka `/register/verify/` dan memasukkan kode.
4. Kalau benar → akun **aktif** → bisa login.
5. Kalau kode salah berulang kali → percobaan dibatalkan dan harus minta kode baru.

Aturan OTP: berlaku **5 menit**, maksimal **5 kali salah**, **sekali pakai**, kode disimpan dalam bentuk teracak (bukan angka asli), dan kirim ulang punya jeda **60 detik**.

### 10.2 Login

1. Pengguna memasukkan username/email + password.
2. Sistem memeriksa kecocokan → kalau benar, sesi (status login) dibuat.
3. Pengguna dialihkan ke halaman sesuai peran: staf → `/kelola/`, pelanggan/PIC → `/catalog/`.

### 10.3 Pemesanan (booking)

1. Customer membuka katalog atau halaman booking.
2. Memilih layanan, paket, atau barang sewaan → mengisi tanggal, lokasi, catatan.
3. Sistem membuat: satu `Booking` (pesanan), beberapa `BookingItem` (isi pesanan), dan kalau ada barang sewaan → `InventoryReservation`.
4. Status awal: **Menunggu konfirmasi** — setiap perubahan status berikutnya selalu tercatat di riwayat.

**Status pesanan:**

| Status | Arti |
|---|---|
| `pending` | Menunggu konfirmasi staf |
| `confirmed` | Sudah dikonfirmasi — lanjut ke pembayaran/proses |
| `cancelled` | Dibatalkan |
| `completed` | Selesai (acara sudah terlaksana) |

### 10.4 Pembayaran

1. Customer membuka detail pesanan → mengunggah foto bukti bayar.
2. Sistem menyimpan pembayaran dengan status **Menunggu verifikasi**.
3. Staf membuka `/kelola/pembayaran/` → memeriksa bukti → **verifikasi** atau **tolak**.
4. Kalau ditolak → customer mengunggah bukti baru.
5. Kalau terverifikasi → tercatat siapa yang memverifikasi dan kapan.

**Jenis pembayaran:** DP (uang muka) atau Pelunasan.
**Metode:** Transfer bank, Tunai, QRIS, E-wallet.
**Status:** Menunggu verifikasi → Terverifikasi / Ditolak / Kedaluwarsa.

### 10.5 Peminjaman antar kampus

1. PIC membuka `/peminjaman-kampus/` → mengajukan peminjaman (barang, tanggal, keperluan, file surat).
2. Sistem menyimpan dengan status **Menunggu persetujuan**.
3. Staf membuka `/kelola/peminjaman-kampus/` → menyetujui atau menolak.
4. Kalau disetujui → barang diserahkan → status **Sedang dipinjam** → saat kembali → **Dikembalikan**.
5. PIC bisa membatalkan pengajuannya selama masih menunggu.

**Status peminjaman:** `pending` (menunggu), `approved` (disetujui), `rejected` (ditolak), `borrowed` (sedang dipinjam), `returned` (sudah kembali), `cancelled` (dibatalkan).

### 10.6 Alur booking → pembayaran (flowchart)

```mermaid
flowchart TD
    A[Customer pilih layanan/paket] --> B[Buat Booking pending]
    B --> C[Staf konfirmasi/tolak]
    C -->|Confirmed| D[Customer upload bukti bayar]
    D --> E[Staf verifikasi pembayaran]
    E -->|Verified| F[Proses layanan/jadwal]
    F --> G[Booking completed]
    C -->|Cancelled| X[Dibatalkan]
```

### 10.7 Reservasi inventaris untuk pesanan

1. Saat booking memakai barang, sistem membuat `InventoryReservation` dengan status **Direservasi**.
2. Saat dipakai pada hari acara → **Dipakai**.
3. Setelah selesai → **Dikembalikan** (atau **Dibatalkan** kalau pesanan batal).
4. Kondisi barang sendiri dicatat terpisah: Baik / Rusak / Maintenance.

### 10.8 Ulasan dan sentimen

1. Setelah pesanan selesai, customer membuka `/orders/<id>/ulasan/` → menulis ulasan + rating.
2. Sistem otomatis menganalisis teks ulasan (`bookings/sentiment.py`) → menghasilkan label **positif/negatif/netral** + skor.
3. Hasilnya tersimpan di tabel ulasan dan tampil di halaman ulasan customer maupun staf.

### 10.9 Invoice

1. Customer/staf membuka `/orders/<id>/invoice/`.
2. Sistem menyusun halaman invoice dari data pesanan dan pembayaran.
3. Bisa dicetak langsung atau diunduh sebagai PDF (memakai WeasyPrint).

---

## BAB XI — API dan Routing

### 11.1 API itu apa, dengan bahasa biasa?

Bayangkan aplikasi web LAREH adalah **toko**. Halaman web adalah **etalase dan kasir** yang dipakai manusia. **API** adalah **pintu khusus di belakang toko** yang hanya melayani aplikasi lain (atau tools seperti Postman) — mereka mengirim permintaan dalam format JSON dan menerima balasan data JSON, tanpa melihat tampilan apa pun.

Di LAREH, semua API ada di bawah alamat yang diawali `/api/`.

### 11.2 Peta alamat utama (`config/urls.py`)

| Alamat | Tujuan |
|---|---|
| `/` | Halaman web (ditangani `pages/urls.py`) |
| `/admin/` | Panel admin bawaan Django (untuk inspeksi data) |
| `/api/auth/` | API akun: register, login, OTP, reset password |
| `/api/services/` | API layanan |
| `/api/packages/` | API paket |
| `/api/bookings/` | API pesanan |
| `/api/schedules/` | API jadwal |
| `/api/inventory/` | API inventaris |
| `/api/payments/` | API pembayaran |
| `/api/galleries/` | API galeri |
| `/api/reports/` | API laporan |

### 11.3 Rekapitulasi endpoint

Berdasarkan 10 file `urls.py` milik tiap modul API: ada **15 ViewSet** (satu ViewSet ≈ satu kelompok endpoint CRUD: buat, baca, ubah, hapus), **11 APIView eksplisit** di `accounts/urls.py`, dan **4 aksi kustom** (`change-status`, `status-history`, `verify`, `reject`). Totalnya **30 grup pola URL** yang mencakup **105 operasi route-method**. Selain itu ada **33 rute halaman web** di `pages/urls.py`, plus `/admin/`.

### 11.4 Daftar endpoint API (untuk referensi)

| Method | Endpoint | Fungsi | Akses |
|---|---|---|---|
| POST | `/api/auth/register/` | Registrasi publik | Siapa saja |
| POST | `/api/auth/verify-registration/` | Verifikasi OTP registrasi | Siapa saja |
| POST | `/api/auth/resend-registration-otp/` | Kirim ulang OTP registrasi | Siapa saja |
| POST | `/api/auth/forgot-password/` | Minta OTP reset password | Siapa saja |
| POST | `/api/auth/verify-password-reset-otp/` | Verifikasi OTP reset | Siapa saja |
| POST | `/api/auth/resend-password-reset-otp/` | Kirim ulang OTP reset | Siapa saja |
| POST | `/api/auth/confirm-password-reset/` | Simpan password baru | Siapa saja (dengan token reset) |
| POST | `/api/auth/login/` | Login → dapat token | Siapa saja |
| POST | `/api/auth/logout/` | Logout | Yang sudah login |
| GET/PUT/PATCH | `/api/auth/me/` | Profil sendiri | Yang sudah login |
| POST | `/api/auth/change-password/` | Ganti password | Yang sudah login |
| CRUD | `/api/auth/users/` | Kelola pengguna | Admin/superadmin (detail: buat user baru khusus superadmin; admin BKMM hanya mengelola client/PIC) |
| CRUD | `/api/services/categories/` | Kategori layanan | Lihat: siapa saja; ubah/hapus: admin |
| CRUD | `/api/services/` | Layanan | Lihat: siapa saja (hanya yang aktif); ubah/hapus: admin |
| CRUD | `/api/packages/` | Paket | Lihat: siapa saja; ubah/hapus: admin |
| CRUD | `/api/bookings/` | Pesanan | Yang login (customer/PIC hanya melihat pesanannya sendiri) |
| POST | `/api/bookings/{id}/change-status/` | Ubah status pesanan | Admin |
| GET | `/api/bookings/{id}/status-history/` | Riwayat status | Pemilik pesanan / staf |
| CRUD | `/api/schedules/groups/` | Kelompok seniman | Lihat: siapa saja; ubah/hapus: admin |
| CRUD | `/api/schedules/members/` | Anggota kelompok | Lihat: siapa saja (terbatas untuk non-staf); ubah/hapus: admin |
| CRUD | `/api/schedules/` | Jadwal | Yang login; ubah/hapus: admin |
| CRUD | `/api/inventory/categories/` | Kategori inventaris | Lihat: siapa saja; ubah/hapus: admin |
| CRUD | `/api/inventory/items/` | Barang inventaris | Lihat: siapa saja (hanya yang aktif); ubah/hapus: admin |
| CRUD | `/api/inventory/reservations/` | Reservasi barang | Yang login (hanya miliknya / staf) |
| CRUD | `/api/payments/` | Pembayaran | Yang login; ubah/hapus: admin |
| POST | `/api/payments/{id}/verify/` | Verifikasi pembayaran | Admin |
| POST | `/api/payments/{id}/reject/` | Tolak pembayaran | Admin |
| CRUD | `/api/galleries/albums/` | Album galeri | Lihat: siapa saja (album terbit); ubah/hapus: admin |
| CRUD | `/api/galleries/images/` | Foto galeri | Lihat: siapa saja; ubah/hapus: admin |
| CRUD | `/api/reports/` | Laporan | Admin |

### 11.5 Daftar alamat halaman web (`pages/urls.py`)

| Alamat | Fungsi | Akses |
|---|---|---|
| `/` | Beranda | Publik |
| `/login/` | Login | Publik |
| `/logout/` | Logout | Sudah login |
| `/register/` | Daftar akun | Publik |
| `/register/verify/` | Masukkan OTP registrasi | Sesi OTP |
| `/forgot-password/` | Lupa password (minta OTP) | Publik |
| `/forgot-password/verify/` | Verifikasi OTP reset | Sesi OTP |
| `/forgot-password/reset/` | Masukkan password baru | Sesi token reset |
| `/terms/` | Syarat & ketentuan | Publik |
| `/catalog/` | Katalog layanan | Publik/masuk (sesuai view) |
| `/galeri/` | Galeri foto | Publik |
| `/galeri/<pk>/` | Detail album | Publik |
| `/booking/` | Buat pesanan | Pelanggan login |
| `/orders/` | Daftar pesanan saya | Pelanggan login |
| `/orders/<pk>/` | Detail pesanan | Pemilik pesanan |
| `/orders/<pk>/invoice/` | Unduh invoice | Pemilik/staf (sesuai implementasi) |
| `/orders/<pk>/ulasan/` | Tulis ulasan | Pemilik pesanan |
| `/peminjaman-kampus/` | Pengajuan peminjaman | PIC kampus |
| `/peminjaman-kampus/<pk>/batal/` | Batalkan pengajuan | PIC kampus |
| `/inventaris-kampus/` | Inventaris kampus | PIC kampus |
| `/profile/` | Profil saya | Sudah login |
| `/kelola/` | Dashboard staf | Staf |
| `/kelola/layanan/` | Kelola layanan | Staf |
| `/kelola/paket/` | Kelola paket | Staf |
| `/kelola/pesanan/` | Kelola pesanan | Staf |
| `/kelola/jadwal/` | Kelola jadwal | Staf |
| `/kelola/inventaris/` | Kelola inventaris | Staf |
| `/kelola/peminjaman-kampus/` | Kelola peminjaman kampus | Staf |
| `/kelola/pembayaran/` | Kelola pembayaran | Staf |
| `/kelola/ulasan/` | Kelola ulasan | Staf |
| `/kelola/galeri/` | Kelola galeri | Staf |
| `/kelola/laporan/` | Kelola laporan | Staf |
| `/kelola/pengguna/` | Kelola pengguna | Staf/superadmin (sesuai aksi) |

---

## BAB XII — Desain Antarmuka dan Frontend

### 12.1 Struktur halaman

- **Kerangka global:** `templates/base.html` — sidebar menu di kiri, bar atas (topbar) dengan info pengguna, area isi halaman, footer, dan notifikasi pesan.
- **Halaman publik & login:** beranda, login, register, verifikasi OTP, lupa/reset password, syarat & ketentuan.
- **Halaman pelanggan:** katalog, booking, pesanan, detail pesanan, profil, galeri, peminjaman/inventaris kampus.
- **Halaman staf:** dashboard, layanan, paket, pesanan, jadwal, inventaris, peminjaman kampus, pembayaran, ulasan, galeri, laporan, pengguna.

Semua halaman memakai kerangka yang sama (`base.html`) supaya menu dan tampilan konsisten — kalau menu diganti, cukup diubah di satu tempat.

### 12.2 Gaya dan warna (styling)

- `static/css/style.css` — gaya dasar dan layout; file besar yang juga memuat Bootstrap.
- `static/css/lareh-theme.css` — identitas visual LAREH:
  - Warna utama: **maroon `#8F1D2C`** dan **emas `#C5A15A`**, latar **ivory**.
  - Mengubah variabel bawaan Bootstrap lalu menata hero, sidebar, topbar, tombol, form, tabel, dan halaman login.
  - Tujuannya satu: setiap halaman terasa "LAREH" (bertema Minangkabau), bukan tampilan bawaan Bootstrap.

### 12.3 JavaScript — apa yang bisa dilakukan browser

`static/js/script.js` berisi dua bagian:

1. **Pustaka Bootstrap** (bagian besar yang sudah di-minify) — menyediakan modal, dropdown, toggle, dll.
2. **Script buatan tim**, antara lain:
   - Menyembunyikan layar loading setelah halaman siap.
   - Membuka/menutup sidebar di layar kecil (HP).
   - Notifikasi yang menghilang sendiri setelah beberapa detik.
   - Form booking: memilih antara layanan/paket/inventaris serta menyalakan/menyalakan isian wajib sesuai pilihan.
   - Form register: memastikan password sama, memeriksa syarat PIC kampus, dan menonaktifkan tombol kirim sampai form valid.
   - Galeri foto: menampilkan foto besar saat diklik (lightbox).
   - Menampilkan/menyembunyikan isian PIC kampus.

### 12.4 Responsif (bisa dibuka di HP?)

Ya — mengandalkan kelas Bootstrap dan aturan media query di CSS (sidebar bisa dilipat, topbar menyesuaikan). Namun untuk kepastian visual, tetap perlu dites langsung di beberapa ukuran layar.

### 12.5 Bagaimana frontend dan backend saling terhubung?

- **Cara utama:** form HTML biasa (GET/POST) dikirim ke view Django, lalu view mengirimkan halaman HTML baru — tidak ada kerangka frontend terpisah.
- **Data dinamis** diisi lewat *context* template Django (variabel yang dikirim view ke template).
- **Tidak ditemukan** pemanggilan besar-besaran fetch/axios di script custom — artinya API DRF lebih ditujukan untuk pemakaian programatik (aplikasi lain/Postman), bukan untuk menggerakkan halaman web ini.

---

## BAB XIII — Laporan, Analytics, dan Pengolahan Data

### 13.1 Dashboard dan laporan

- **Dashboard staf** (`pages/views_kelola.py:dashboard`) menghitung dan menampilkan angka-angka penting dari data pesanan, pembayaran, jadwal, inventaris, dan lainnya — seperti "berapa pesanan baru minggu ini", "berapa pembayaran menunggu verifikasi".
- **Halaman laporan** (`views_kelola.py:reports`) dipakai mengelola ringkasan dan arsip laporan.
- **Model `Report`** menyimpan metadata laporan: jenis, periode, file hasil, ringkasan, dan siapa yang membuat.

### 13.2 Sumber data

Semua angka berasal dari SQLite lewat Django ORM — yaitu data pesanan, pembayaran, jadwal, inventaris, ulasan, dan seterusnya. Tidak ada sumber data eksternal.

### 13.3 Analisis sentimen ulasan — cara kerjanya

**Status: sudah diimplementasikan, tapi dengan aturan sederhana (rule-based), bukan model AI yang dilatih.**

Cara kerjanya, diceritakan sederhana:

1. **Masukan:** teks ulasan pelanggan.
2. **Pembersihan:** teks diubah huruf kecilnya, dipecah jadi kata-kata, singkatan disederhanakan (mis. "gk" → "tidak"), dan akar kata dipangkas (mis. "terbaik" → "baik").
3. **Penilaian:** tiap kata dicocokkan dengan **kamus positif dan negatif**. Ada juga aturan khusus:
   - **Negasi:** kata "tidak" membalik makna ("tidak bagus" → negatif).
   - **Penguat:** kata "sangat" memperkuat nilai.
   - **Bigram:** pasangan kata (mis. "tidak puas") dinilai bersama.
4. **Keluaran:** label (`positive`/`negative`/`neutral`) + skor angka.
5. **Penyimpanan:** label dan skor disimpan di kolom ulasan.
6. **Tampilan:** muncul di halaman ulasan pelanggan dan panel staf.

Ini bukan machine learning — tidak ada model yang dilatih. Kelebihannya: ringan dan mudah dipahami. Kekurangannya: pemahaman bahasanya terbatas pada isi kamus.

### 13.4 Yang belum ada

- Model AI/ML/LLM untuk rekomendasi atau sentimen yang lebih pintar.
- Grafik/dashboard interaktif — tidak terlihat pustaka chart (Chart.js dll.) di aset custom; tampilan dashboard kemungkinan besar berupa kartu angka dan tabel biasa.

---

## BAB XIV — Konfigurasi dan Deployment

### 14.1 Pengaturan Django

- Semua pengaturan ada di `config/settings.py`.
- File `.env` (berisi rahasia seperti password email dan kunci terenkripsi) dibaca otomatis saat aplikasi nyala.
- `DEBUG` (mode tampilan error detail) **default-nya mati**; nyalakan hanya untuk pengembangan lokal dengan `DJANGO_DEBUG=True`.
- `SECRET_KEY` wajib diisi saat online (production) kalau `DEBUG` mati.
- `ALLOWED_HOSTS` (daftar domain yang boleh melayani aplikasi) diatur lewat env; default: localhost, 127.0.0.1, dan `.pythonanywhere.com`.

### 14.2 Database

- Default: file `db.sqlite3` di folder proyek. Lokasinya bisa diganti dengan variabel `DJANGO_DB_PATH`.

### 14.3 File tampilan (static) dan file upload (media)

- File tampilan: folder `static/` dibaca, hasil kumpulannya (`collectstatic`) disimpan di `staticfiles/`, dan disajikan oleh WhiteNoise saat online.
- File upload: masuk ke `media/` dan dilayani lewat alamat `media/`.

### 14.4 Keamanan

- Pengaman bawaan Django aktif: CSRF (anti-palsu-form), sesi aman, dan sebagainya; redirect HTTPS dan HSTS bisa dinyalakan lewat env (default mati).
- Password wajib memenuhi standar kekuatan Django.
- Pengiriman OTP punya batas permintaan (rate limit) khusus: `otp_request` dan `otp_verify`.

### 14.5 Email

- Default: pesan (termasuk OTP) dicetak di console server — berguna saat pengembangan.
- Untuk email sungguhan: isi kredensial SMTP di `.env` (`DJANGO_EMAIL_*`). Cara termudah memakai Gmail: aktifkan 2-Step Verification, buat **App Password**, lalu isi datanya dan restart server. Tes dengan `python manage.py send_test_email email@tujuan`.

### 14.6 Menjalankan aplikasi di komputer sendiri (Windows/PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8100
```

Lalu buka `http://127.0.0.1:8100/`.

Penjelasan singkat tiap langkah:

1. `py -3.12 -m venv .venv` — membuat kotak Python terisolasi untuk proyek ini.
2. `Activate.ps1` — "masuk" ke kotak itu.
3. `pip install -r requirements.txt` — memasang semua library yang dibutuhkan.
4. `migrate` — membuat/menyesuaikan tabel database.
5. `runserver 8100` — menyalakan aplikasi di port 8100.

### 14.7 Deployment (meng-online-kan)

- Panduan lengkap: `docs/deploy-pythonanywhere.md`.
- WhiteNoise dipakai untuk file tampilan; file upload perlu pengaturan layanan statis sesuai hosting.
- **Jangan pernah** meng-commit `.env`, rahasia, atau kredensial ke Git.

### 14.8 Credential

**Tidak ada rahasia/kredensial yang dicantumkan dalam dokumen ini.** File `.env` ada di repo lokal, tetapi isinya tidak disalin ke sini.

---

## BAB XV — Panduan Pengembangan dan Pemeliharaan

### 15.1 Cara memahami repo dengan cepat (urutan yang disarankan)

1. Baca `README.md` untuk gambaran umum, lalu `config/settings.py` untuk melihat pengaturannya.
2. Baca `config/urls.py` (peta alamat utama) lalu `pages/urls.py` (semua halaman web).
3. Telusuri model tiap modul (`*/models.py`) — di sinilah bentuk data dijelaskan.
4. Telusuri view halaman (`pages/views_*.py`) untuk memahami alur dari sisi pengguna.
5. Terakhir, telusuri API (`*/views.py`, `*/serializers.py`, `*/urls.py`) kalau butuh sisi layanan data.

### 15.2 Resep: menambah fitur web baru

1. **Data dulu:** kalau perlu menyimpan data baru, ubah/tambah model di `modul/models.py` → jalankan `python manage.py makemigrations` lalu `python manage.py migrate`.
2. **Logika:** tambah fungsi view baru di `pages/views_customer.py` atau `pages/views_kelola.py`.
3. **Alamat:** daftarkan alamat baru di `pages/urls.py`.
4. **Tampilan:** buat template baru di `templates/...` dan tambahkan linknya di menu (`templates/base.html`).
5. **Gaya/JS:** tambahkan di `static/` kalau perlu.
6. **Hak akses:** pasang decorator yang sesuai dari `pages/decorators.py`.
7. **Uji:** tulis test di `pages/tests.py` lalu jalankan `python manage.py test`.

### 15.3 Resep: menambah endpoint API baru

1. Sesuaikan serializer (pengubah data model ↔ JSON) di `modul/serializers.py`.
2. Tambah atau ubah viewset/APIView di `modul/views.py`.
3. Daftarkan rutenya di `modul/urls.py`.
4. Pastikan permission-nya benar: mana yang boleh dilihat publik, mana yang khusus admin.
5. Uji lewat Postman (konfigurasinya sudah ada di folder `postman/`).

### 15.4 Cara debugging (mencari masalah)

- `python manage.py check` — memeriksa konfigurasi tanpa menjalankan server.
- `python manage.py test` — menjalankan seluruh test otomatis.
- Buka `/admin/` untuk melihat isi database langsung.
- Lihat console server — kode OTP saat pengembangan dicetak di sana (kalau email belum dikonfigurasi).
- Kalau halaman error detail muncul, nyalakan `DJANGO_DEBUG=True` di `.env` (khusus lokal!).

### 15.5 Pengujian

Test yang tersedia: `accounts/tests.py`, `accounts/test_otp.py`, `bookings/tests.py`, `galleries/tests.py`, `inventory/tests.py`, `packages/tests.py`, `payments/tests.py`, `reports/tests.py`, `schedules/tests.py`, `services/tests.py`, `pages/tests.py`, `pages/test_campus_loan_access.py`, `pages/test_invoice.py`, `pages/test_review.py`.

Jalankan semua test:

```powershell
python manage.py test
```

**Kebiasaan yang disarankan:** setiap kali mengubah logika penting (OTP, booking, verifikasi pembayaran), jalankan test dulu sebelum menyimpan perubahan.

---

## BAB XVI — Status dan Evaluasi Proyek

### 16.1 Status fitur (berdasarkan audit source code)

| Fitur | Status | Catatan |
|---|---|---|
| Login/logout | Sudah jalan | Lewat web dan lewat API token |
| Registrasi + OTP email | Sudah jalan | Ada jeda kirim ulang, batas percobaan, kode disimpan teracak |
| Reset password OTP | Sudah jalan | Token reset sekali pakai |
| Katalog layanan/paket | Sudah jalan | Web + API |
| Booking | Sudah jalan | Web + API + riwayat status |
| Jadwal & kelompok seniman | Sudah jalan | Panel kelola + API |
| Inventaris & reservasi | Sudah jalan | Web + API |
| Peminjaman antar kampus | Sebagian | Model + halaman web ada; API khusus belum ada |
| Pembayaran & verifikasi | Sudah jalan | Upload bukti, verifikasi/tolak |
| Invoice | Sudah jalan | Halaman invoice; PDF via WeasyPrint |
| Galeri | Sudah jalan | Web + API |
| Laporan/dashboard | Sudah jalan | Dasar operasional |
| Manajemen pengguna | Sudah jalan | Panel kelola + API |
| Sentimen ulasan | Sudah jalan (berbasis kamus) | Bukan model AI |
| Grafik/analytics lanjutan | Terbatas | Pustaka chart khusus belum terlihat |
| Notifikasi realtime/push | Belum ada | — |
| Payment gateway | Belum ada | Masih transfer manual + upload bukti |

### 16.2 Temuan teknis

- **File tampilan terlalu besar:** `static/js/script.js` dan `static/css/style.css` mencampur kode pustaka pihak ketiga dengan kode sendiri — menyulitkan perawatan.
- **Dua file CSS tema** (`style.css` + `lareh-theme.css`) — normal, tapi perlu kesepakatan siapa mengatur apa supaya tidak saling menimpa.
- **Dokumentasi lama kadang tidak sinkron** dengan kode terbaru; jumlah model dan endpoint terus berubah seiring migrasi.
- **Peminjaman kampus belum punya API** padahal model dan halaman webnya sudah ada.
- **File hasil operasi (database, upload, kumpulan aset)** ada di folder kerja lokal — perlu kebijakan jelas mana yang boleh ikut di-commit ke Git.
- **Keamanan:** jangan commit `.env`; mode debug default sudah mati, tapi pengaturan keamanan di hosting tetap perlu diperiksa.

### 16.3 Rekomendasi (tanpa mengubah kode)

1. Pisahkan script buatan sendiri dari pustaka pihak ketiga supaya mudah dirawat.
2. Tambahkan API peminjaman kampus kalau nanti dibutuhkan integrasi dari aplikasi lain.
3. Perbanyak test untuk alur penting: OTP, booking, verifikasi pembayaran, peminjaman kampus.
4. Buat dokumentasi API otomatis (OpenAPI/Swagger) kalau API akan dipakai pihak luar.
5. Bersihkan file hasil operasi dari tracking Git kalau tidak diperlukan.

---

## BAB XVII — Indeks dan Referensi Teknis

### 17.1 Indeks cepat — mau ubah apa, buka mana

| Kebutuhan | Lokasi |
|---|---|
| Konfigurasi Django | `config/settings.py` |
| Peta alamat utama | `config/urls.py` |
| Peta alamat halaman web | `pages/urls.py` |
| Login/daftar/lupa password (web) | `pages/views_auth.py`, `templates/auth/*` |
| Penjaga akses halaman | `pages/decorators.py` |
| Model pengguna/profil/OTP | `accounts/models.py` |
| Logika OTP email | `accounts/services.py` |
| API akun | `accounts/views.py`, `accounts/urls.py` |
| Model layanan | `services/models.py` |
| Model paket | `packages/models.py` |
| Model pesanan/ulasan | `bookings/models.py` |
| Analisis sentimen ulasan | `bookings/sentiment.py` |
| Model jadwal/kelompok | `schedules/models.py` |
| Model inventaris/reservasi/peminjaman | `inventory/models.py` |
| Model pembayaran | `payments/models.py` |
| Model galeri | `galleries/models.py` |
| Model laporan | `reports/models.py` |
| Halaman pelanggan | `pages/views_customer.py`, `templates/customer/*` |
| Halaman panel staf | `pages/views_kelola.py`, `templates/kelola/*` |
| Invoice | `pages/views_invoice.py`, `templates/invoices/invoice.html` |
| Gaya utama | `static/css/style.css`, `static/css/lareh-theme.css` |
| JavaScript tampilan | `static/js/script.js` |
| Daftar library | `requirements.txt` |
| Panduan deploy | `docs/deploy-pythonanywhere.md` |
| ERD referensi lama | `ERD.mmd` |
| ERD hasil audit | `docs/guidebook/LAREH_Database_ERD.mmd` |
| Arsitektur hasil audit | `docs/guidebook/LAREH_System_Architecture.mmd` |

### 17.2 Indeks modul Django

| Modul | models | views | urls | admin | serializers | services | tests |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| accounts | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| bookings | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| galleries | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| inventory | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| packages | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| payments | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| reports | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| schedules | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| services | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| pages | - | ✓ (terpecah) | ✓ | - | - | - | ✓ |
| config | - | - | ✓ | - | - | - | - |

### 17.3 Dokumen pendamping

- `docs/guidebook/LAREH_Technical_Project_Guidebook.docx` (versi DOCX — dokumen ini)
- `docs/guidebook/LAREH_Technical_Project_Guidebook.pdf` (versi PDF)
- `docs/guidebook/LAREH_Project_File_Inventory.md` (daftar file lengkap)
- `docs/guidebook/LAREH_Feature_Code_Mapping.md` (pemetaan fitur → kode)
- `docs/guidebook/LAREH_System_Architecture.mmd` (diagram arsitektur)
- `docs/guidebook/LAREH_Database_ERD.mmd` (diagram relasi database)
- `docs/guidebook/LAREH_Developer_Quick_Guide.md` (panduan singkat developer)

---

## BAB XVIII — Glosarium dan Tanya Jawab

### 18.1 Glosarium — istilah dan artinya dengan bahasa biasa

| Istilah | Arti sederhana |
|---|---|
| **Aplikasi web** | Program yang dijalankan lewat browser, tidak perlu diinstal |
| **Backend** | Bagian "dapur" sistem: logika dan data yang berjalan di server |
| **Frontend** | Bagian yang dilihat pengguna: tampilan, tombol, warna |
| **Django** | Kerangka kerja Python untuk membangun aplikasi web dengan cepat dan aman |
| **ORM** | Cara mengakses database memakai bahasa Python, tanpa menulis SQL manual |
| **Model** | Cara menulis bentuk tabel database dalam Python |
| **Migrasi** | Catatan otomatis perubahan struktur database; bisa dijalankan ulang agar semua komputer sama |
| **View** | Fungsi yang menangani satu permintaan halaman/endpoint: menerima data, memproses, mengirim jawaban |
| **Template** | Kerangka tampilan halaman (HTML) yang diisi data lalu ditampilkan |
| **URL / Routing** | Peta: alamat apa ditangani oleh fungsi yang mana |
| **API** | Pintu khusus untuk aplikasi lain mengambil/mengirim data dalam format JSON |
| **JSON** | Format data teks yang umum dipakai API (mirip struktur `{key: value}`) |
| **Endpoint** | Satu alamat API (misalnya `/api/bookings/`) |
| **DRF** | Django REST Framework — pustaka untuk membangun API di Django |
| **ViewSet** | Kelas yang otomatis menyediakan operasi buat/baca/ubah/hapus untuk satu jenis data |
| **Serializer** | Pengubah data database ↔ JSON (dan sebaliknya), sekaligus memeriksa data yang masuk |
| **Session** | Cara server mengingat bahwa seseorang sudah login di browsernya |
| **Token** | "Kartu akses" berupa teks yang harus dikirim aplikasi lain setiap kali meminta data |
| **OTP** | Kode sekali pakai (di sini 6 digit) yang dikirim ke email untuk membuktikan kepemilikan akun |
| **Hash** | Data yang sudah dikunci/diacak permanen — mustahil dibalik jadi aslinya, dipakai menyimpan password/OTP dengan aman |
| **CSRF** | Pengaman yang mencegah form dipalsukan dari situs lain |
| **CORS** | Aturan yang mengizinkan/menolak situs lain mengakses API |
| **Static files** | File tampilan: CSS, JS, font, gambar bawaan |
| **Media files** | File hasil upload pengguna: foto, bukti bayar, surat |
| **WhiteNoise** | Pustaka untuk menyajikan file tampilan saat aplikasi sudah online |
| **SQLite** | Database sederhana berbentuk satu file — praktis untuk proyek kecil-menengah |
| **.env** | File berisi pengaturan rahasia (password, kunci) yang tidak boleh dibagikan |
| **Role/Peran** | Jenis pengguna: superadmin, admin BKMM, client, PIC kampus |
| **Decorator** | "Stempel" yang dipasang di depan fungsi view untuk memberi syarat (misalnya: wajib login) |
| **CRUD** | Create, Read, Update, Delete — istilah umum untuk membuat/membaca/mengubah/menghapus data |
| **Monolitik** | Semua bagian sistem ada dalam satu proyek besar (kebalikan dari dipecah jadi banyak layanan kecil) |
| **Rule-based** | Berdasarkan aturan tetap (misalnya kamus kata), bukan model AI yang dilatih |
| **Invoice** | Tagihan resmi berisi rincian pesanan dan pembayaran |
| **PIC** | Person In Charge — penanggung jawab, di sini perwakilan kampus |
| **DP** | Down payment — uang muka |

### 18.2 Tanya jawab umum

**Q: Saya pemula, dari mana harus mulai membaca proyek ini?**
A: Urutan yang disarankan: baca BAB I (pengenalan) → BAB III (struktur folder) → BAB X (alur bisnis) → BAB XV (panduan pengembangan). Setelah itu baru masuk kode.

**Q: Kenapa ada dua tempat halaman web — `/...` dan `/kelola/...`?**
A: `/...` untuk pelanggan dan pengunjung; `/kelola/...` khusus staf BKMM. Pemisahan ini juga dijaga oleh fungsi penjaga di `pages/decorators.py`.

**Q: Kenapa setelah daftar akun tidak langsung bisa login?**
A: Karena akun harus diaktifkan dulu dengan kode OTP yang dikirim ke email. Ini mencegah orang mendaftar memakai email orang lain.

**Q: Di mana kode OTP disimpan? Apakah aman?**
A: Kode aslinya tidak pernah disimpan — yang disimpan adalah bentuk teracaknya (hash). Jadi walau database bocor, kode OTP tidak bisa dibaca.

**Q: Kenapa peminjaman antar kampus tidak punya API?**
A: Fitur ini dibangun lewat halaman web dulu; kebutuhan API-nya belum diminta. Model dan tampilannya sudah siap, jadi tinggal ditambahkan kalau diperlukan.

**Q: Apakah sistem ini memakai AI?**
A: Tidak untuk saat ini. Analisis sentimen ulasan memakai kamus kata dan aturan (negasi, penguat), bukan model AI yang dilatih.

**Q: Kenapa file `script.js` dan `style.css` begitu besar?**
A: Di dalamnya tergabung pustaka pihak ketiga (Bootstrap) sekaligus kode buatan tim. Ini memang praktis di awal, tapi perlu dipisah agar mudah dirawat (lihat rekomendasi BAB XVI).

**Q: Bagaimana cara mengganti warna tema?**
A: Ubah di `static/css/lareh-theme.css` — warna utama ada di bagian variabel maroon (`#8F1D2C`) dan emas (`#C5A15A`).

**Q: Kenapa email OTP tidak masuk?**
A: Saat pengembangan, email memang tidak benar-benar dikirim — kodenya muncul di console server. Agar masuk ke inbox sungguhan, isi kredensial SMTP di `.env` lalu restart server (lihat BAB XIV.5).

**Q: Apakah file `.env` dan `db.sqlite3` boleh di-commit ke Git?**
A: Tidak. Keduanya berisi data rahasia/lokal. `.env` sudah masuk `.gitignore`; jaga agar file tersebut tidak ikut ter-commit.

### 18.3 Masalah umum dan cara mengatasinya

| Masalah | Penyebab yang mungkin | Cara mengatasi |
|---|---|---|
| Server tidak bisa nyala | Library belum terpasang / env salah | Jalankan ulang `pip install -r requirements.txt` dan `python manage.py migrate` |
| Error "template not found" | Nama template salah atau folder salah | Periksa nama file di `templates/` dan path yang dipanggil di view |
| Halaman bilang "login dulu" terus | Sesi habis atau decorator membatasi akses | Login ulang; cek apakah peran Anda cocok dengan halaman itu |
| OTP tidak menerima email | SMTP belum dikonfigurasi | Lihat kode OTP di console server; untuk email sungguhan isi `.env` (BAB XIV.5) |
| Perubahan kolom database tidak muncul | Migrasi belum dijalankan | `python manage.py makemigrations` lalu `python manage.py migrate` |
| Test gagal setelah ubah kode | Perubahan mematahkan perilaku lama | Baca pesan error test, perbaiki, jalankan lagi `python manage.py test` |
| Tampilan berantakan setelah edit CSS | File CSS besar dan saling menimpa | Cek dulu apakah perubahan ada di `style.css` atau `lareh-theme.css`; ubah sedikit-sedikit |
| 404 (halaman tidak ada) | Alamat belum terdaftar di URL | Daftarkan rutenya di `pages/urls.py` |

---

## Penutup

Dokumen ini memberikan peta lengkap untuk memahami, menjalankan, mengevaluasi, dan melanjutkan pengembangan LAREH — disusun dengan bahasa sederhana supaya mudah diikuti, namun tetap merujuk ke file aktual di repository. Untuk detail file-per-file dan pemetaan fitur granular, gunakan dua dokumen pendamping: inventaris file dan feature mapping. Kalau menemui istilah yang belum dipahami, kembali ke **BAB XVIII — Glosarium**.
