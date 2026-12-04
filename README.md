# WEB-BKMM

Sistem Informasi Pemesanan dan Manajemen Layanan BKMM. Proyek ini memisahkan
backend Django (REST API) dan frontend statis (HTML, CSS, JavaScript, Bootstrap 5)
dalam satu repository.

## Status proyek

Saat ini berada pada **Tahap 1 — Project Foundation (scaffolding)**.

Sudah disiapkan:

- Proyek Django di `backend/` dengan konfigurasi `config/`.
- Sembilan aplikasi Django: `accounts`, `services`, `packages`, `bookings`,
  `schedules`, `inventory`, `payments`, `galleries`, dan `reports`.
- Struktur frontend di `frontend/` beserta halaman dasar `index.html`.
- Database SQLite3 dikonfigurasi melalui Django ORM.
- Pemeriksaan konfigurasi Django berhasil (`manage.py check`).

Belum diimplementasikan:

- Custom user model dan autentikasi.
- Django REST Framework dan endpoint API.
- Model, serializer, view, dan business logic setiap aplikasi.
- Migrasi database dan data awal.
- Fitur katalog, booking, pembayaran, jadwal, inventaris, dan laporan.

> **Penting:** migrasi database belum dijalankan. Custom user model
> (`accounts.User`) harus dibuat **sebelum** `makemigrations`/`migrate` pertama.
> Jika `migrate` dijalankan sekarang, Django akan membuat tabel `auth_user`
> bawaan yang nantinya menyulitkan penggantian user model.

## Teknologi

| Bagian | Teknologi |
|---|---|
| Backend | Python 3.12, Django 6.1.3 |
| API (rencana) | Django REST Framework |
| Database | SQLite3 (`backend/db.sqlite3`) |
| Frontend | HTML5, CSS3, JavaScript Vanilla, Bootstrap 5.3.3, Bootstrap Icons |
| Autentikasi (rencana) | Django Authentication, custom user model, Google OAuth |
| Penyimpanan file | Local media storage |

Dependency backend saat ini tercatat di `backend/requirements.txt`. Dependency
tahap berikutnya (DRF, CORS, Pillow, dan sebagainya) akan diaktifkan saat
implementasi tahap terkait.

## Struktur direktori

```text
web-bkmm/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/                 # settings, urls, asgi, wsgi
│   ├── accounts/               # user, profil, role, autentikasi
│   ├── services/               # kategori dan layanan
│   ├── packages/               # paket bundle dan komposisinya
│   ├── bookings/               # pemesanan, item, riwayat status
│   ├── schedules/              # grup, anggota, jadwal
│   ├── inventory/              # kategori, barang, reservasi
│   ├── payments/               # pembayaran dan bukti pembayaran
│   ├── galleries/              # galeri kegiatan
│   └── reports/                # laporan operasional
│
├── frontend/
│   ├── index.html
│   ├── pages/
│   │   ├── auth/               # halaman login/registrasi (tahap berikutnya)
│   │   ├── customer/           # halaman pelanggan (tahap berikutnya)
│   │   └── admin/              # halaman dashboard admin (tahap berikutnya)
│   ├── components/             # komponen tampilan bersama
│   └── assets/
│       ├── css/style.css
│       ├── js/main.js
│       ├── images/
│       └── icons/
│
├── .gitignore
├── README.md
├── progress.md
└── sistemflow.mmd
```

Setiap aplikasi Django memiliki file dasar: `models.py`, `views.py`, `admin.py`,
`apps.py`, `tests.py`, serta file pendukung `serializers.py`, `urls.py`,
`permissions.py`, dan `services.py`. Isinya masih berupa kerangka dan akan diisi
sesuai tahapan pengembangan.

## Prasyarat

- Windows dengan PowerShell.
- Python 3.12.
- Git.
- Visual Studio Code (disarankan).
- Browser modern.

## Persiapan pertama kali

Jalankan dari folder root proyek:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Jika virtual environment `.venv` sudah ada, cukup aktifkan dan instal dependency:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

## Menjalankan server

```powershell
.\.venv\Scripts\Activate.ps1
cd backend
python manage.py runserver 8100
```

Buka [http://127.0.0.1:8100/](http://127.0.0.1:8100/).

Untuk melihat scaffold frontend secara terpisah, dari folder root jalankan:

```powershell
python -m http.server 5500 --directory frontend
```

Lalu buka [http://127.0.0.1:5500/](http://127.0.0.1:5500/).

## Pemeriksaan konfigurasi

```powershell
cd backend
python manage.py check
```

Hasil yang diharapkan:

```text
System check identified no issues (0 silenced).
```

## Migrasi database

Belum dijalankan. Urutan yang benar pada tahap berikutnya:

1. Buat custom user model `accounts.User`.
2. Daftarkan `AUTH_USER_MODEL` di `backend/config/settings.py`.
3. Jalankan `python manage.py makemigrations accounts`.
4. Jalankan `python manage.py migrate`.

Jangan menjalankan `migrate` sebelum langkah 1–2 selesai.

## Aplikasi Django

| Aplikasi | Tanggung jawab |
|---|---|
| `accounts` | User, profil pelanggan, role, autentikasi |
| `services` | Kategori dan layanan |
| `packages` | Paket bundle dan komposisi layanan |
| `bookings` | Pemesanan, item pesanan, riwayat status |
| `schedules` | Grup tari/musik, anggota, jadwal |
| `inventory` | Kategori inventaris, barang, reservasi |
| `payments` | Pembayaran DP dan bukti pembayaran |
| `galleries` | Galeri kegiatan |
| `reports` | Laporan operasional |

## Roadmap

Rencana tahapan lengkap ada di `progress.md`. Ringkasnya:

1. Project foundation dan custom user model.
2. Authentication dan role-based access control.
3. Services dan packages.
4. Booking management.
5. Schedule management.
6. Inventory management.
7. Payment management.
8. Admin dashboard.
9. Reporting.
10. Testing dan finalisasi.

## Konvensi commit

Gunakan tipe commit konvensional (`feat`, `fix`, `docs`, `style`, `refactor`,
`test`, `chore`, `perf`, `build`, `ci`, `revert`). Daftar lengkapnya ada di
`progress.md`.
