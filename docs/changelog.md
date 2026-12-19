# Changelog web-bkmm

Catatan riwayat perubahan proyek [web-bkmm](https://github.com/kimithora/web-bkmm) berdasarkan commit pada repository. Urutan ditulis dari aktivitas terbaru ke terlama.

---
## 8 Desember 2026 — Autentikasi OTP email (registrasi & lupa password)

Kontributor: **Kimi**

- Registrasi publik kini membuat akun **nonaktif** dan mengirim OTP email 6 digit (berlaku 5 menit, maks. 5 percobaan, sekali pakai, cooldown kirim ulang 60 detik, tersimpan sebagai digest HMAC-SHA256); verifikasi via `POST /api/auth/verify-registration/`. Login tetap memakai password; akun buatan superadmin tetap langsung aktif.
- Lupa password melalui OTP: `POST /api/auth/forgot-password/` (respons generik anti-enumeration) → `POST /api/auth/verify-password-reset-otp/` (mengembalikan token reset sekali pakai 10 menit) → `POST /api/auth/confirm-password-reset/`; semua token login lama dicabut setelah reset. Ganti password tetap wajib password lama yang benar.
- Model baru `EmailOTPChallenge` dan `SecurityAuditLog` (migration `accounts.0002`), throttle khusus OTP, dan konfigurasi SMTP melalui environment variables (`DJANGO_EMAIL_*`).
- Pengiriman OTP ke inbox asli: loader `.env` di settings (tanpa dependency baru), template `backend/.env.example` (Gmail SMTP/App Password), dan command `python manage.py send_test_email <email>` untuk memverifikasi konfigurasi SMTP.
- Pengujian: 9 test OTP baru (`backend/accounts/test_otp.py`); total 29 test lolos.

## 8 Desember 2026 — Backend: autentikasi, role, dan API seluruh aplikasi

Kontributor: **Kimi**

- Custom user model `accounts.User` dengan empat role: `superadmin`, `admin_bkmm`, `client`, dan `pic_kampus`; sinkronisasi otomatis flag `is_staff`/`is_superuser` dari role, serta `UserProfile` satu-satu untuk semua role (PIC kampus wajib mengisi nama kampus).
- Autentikasi token DRF: `POST /api/auth/register/` (publik, hanya `client`/`pic_kampus`), `POST /api/auth/login/` (username/email), `POST /api/auth/logout/`, `GET/PATCH /api/auth/me/`, `POST /api/auth/change-password/`, dan manajemen user `/api/auth/users/` (pembuatan akun staf khusus superadmin; admin BKMM hanya mengelola client/PIC kampus).
- Model, serializer, viewset API, permission berbasis role, dan Django admin untuk `services`, `packages`, `bookings` (termasuk perubahan status + riwayat), `schedules`, `inventory`, `payments` (termasuk verifikasi admin), `galleries`, dan `reports`, sesuai `ERD.mmd`.
- Menambahkan Django REST Framework, django-cors-headers, dan Pillow ke `backend/requirements.txt`; konfigurasi CORS, `AUTH_USER_MODEL`, media, dan REST framework di `backend/config/settings.py`.
- Migrasi awal seluruh aplikasi dibuat dan dijalankan; perintah baru `python manage.py seed_demo_users` membuat empat akun demo development (satu per role).
- Pengujian: `manage.py check` bersih, 20 test otomatis lolos (dari folder `backend`), dan smoke test seluruh endpoint list/create berhasil.
- Dokumentasi QA: panduan pengujian untuk System Analyst & QA Engineer di `docs/qa-testing-guide.md` (persiapan, matriks RBAC, kasus uji manual per modul, gap yang perlu dikonfirmasi, dan template laporan bug).

## 6 Desember 2026 — Pembaruan lisensi dan diagram alur sistem

Kontributor: **Kimithora**

- Memperbarui [LICENSE](/c:/kuliah/Semester%203/Praktikum%20Pemrograman%201/web-bkmm/LICENSE) dengan ketentuan copyright, kepemilikan proyek, penggunaan organisasi, pembatasan penggunaan, serta disclaimer.
- Memperbarui dokumentasi kondisi proyek saat ini, termasuk status scaffolding backend dan frontend.
- Memastikan [sistemflow.mmd](/c:/kuliah/Semester%203/Praktikum%20Pemrograman%201/web-bkmm/sistemflow.mmd) tetap merefleksikan alur runtime Django, konfigurasi, database SQLite, dan route admin.
- Dicatat bahwa `custom user model`, migrasi database, REST API, autentikasi, dan seluruh fitur domain belum diimplementasikan.


## 5 Desember 2026 — Merge develop ke main

Kontributor: **Kimithora**

- `24a65e1` — Merge pull request #4 dari `kimithora/develop` ke `main`.
- `f56a095` — Merge branch `main` ke `develop`.
- Perubahan scaffolding backend dan frontend dari branch `develop` sudah masuk ke `main`.

## 4 Desember 2026 — Scaffolding backend dan frontend

Kontributor: **Kimithora**

Commit utama: `845f56a` — feat: add backend and frontend setup and application setup.

- `2e6e2ea` — Merge branch `develop`.

### Backend

- Memindahkan `manage.py` dan folder `config/` ke dalam `backend/` agar sesuai struktur proyek.
- Membuat sembilan aplikasi Django di `backend/`: `accounts`, `services`, `packages`, `bookings`, `schedules`, `inventory`, `payments`, `galleries`, dan `reports`.
- Menambahkan file pendukung pada setiap aplikasi: `serializers.py`, `urls.py`, `permissions.py`, dan `services.py` (masih berupa kerangka).
- Mendaftarkan seluruh aplikasi lokal ke `INSTALLED_APPS` di `backend/config/settings.py`.
- Mengganti aplikasi `akun` lama dengan `accounts` agar sesuai penamaan pada spesifikasi.
- Menambahkan `backend/requirements.txt` (Django 6.1.3).

### Frontend

- Membuat `frontend/index.html` sebagai landing page dasar dengan Bootstrap 5.3.3 dan Bootstrap Icons.
- Menambahkan `frontend/assets/css/style.css` dan `frontend/assets/js/main.js`.
- Membuat folder `frontend/pages/auth`, `frontend/pages/customer`, `frontend/pages/admin`, `frontend/components`, `frontend/assets/images`, dan `frontend/assets/icons`.

### Lainnya

- Memperbarui `.gitignore` untuk `backend/media/` dan `backend/staticfiles/`.
- Memperbarui `README.md` sesuai struktur dan cara menjalankan proyek yang baru.
- Memperbarui `progress.md` dengan catatan scaffolding.

### Hasil pengujian

Perintah dijalankan dari folder `backend`:

```powershell
..\.venv\Scripts\python.exe manage.py check
```

Hasil: `System check identified no issues (0 silenced).`

### Catatan penting

- Migrasi database **belum dijalankan**.
- Custom user model (`accounts.User`) belum dibuat. Jangan menjalankan `makemigrations`/`migrate` sebelum custom user model dan `AUTH_USER_MODEL` dikonfigurasi.
- Seluruh aplikasi masih berupa kerangka; model, serializer, view, permission, dan business logic belum diisi.

## 30 November 2026 — Dokumentasi dan aplikasi akun

Kontributor: **Kimithora**

- `d8c0a41` — feat: add akun Django app. Menambahkan aplikasi Django `akun` beserta `admin.py`, `apps.py`, `models.py`, `tests.py`, `views.py`, dan folder `migrations/` (aplikasi ini kemudian diganti dengan `accounts`).
- `eac39c6` — docs: clarify Git workflow guide. Menambahkan `LICENSE`, `contributing.md`, dan `docs/step.md`; memindahkan `progress.md` menjadi `docs/changelog.md`.
- `f6da088` — docs: add system flow diagram. Menambahkan `sistemflow.mmd` berisi alur sistem proyek.
- `b571005` — docs: update project progress. Memperbarui `progress.md` dengan catatan alur sistem dan `.gitignore`.
- `92a80c9` — chore: add gitignore for Django project. Menambahkan `.gitignore` untuk proyek Django (environment, database, media, dan file IDE/OS).
- `cb6b74f` — chore: initialize Django project and add setup docs. Membuat kerangka awal proyek Django (`manage.py`, `config/settings.py`, `config/urls.py`, `config/asgi.py`, `config/wsgi.py`), `README.md`, dan `progress.md`.

## 30 November 2026 — Kontribusi olpie-8

Kontributor: **olpie-8**

- `66c8bf1` — docs: update git account. Menambahkan catatan akun Git pada `progress.md`.

---

# Conventional Commit Types

Untuk melakukan commit pada repository [web-bkmm](https://github.com/kimithora/web-bkmm) ke depannya:

| Tipe | Fungsi |
|---|---|
| `feat` | Menambahkan fitur baru |
| `fix` | Memperbaiki bug |
| `docs` | Perubahan dokumentasi |
| `style` | Perubahan format kode tanpa mengubah logika |
| `refactor` | Merapikan struktur kode tanpa mengubah perilaku |
| `test` | Menambahkan atau memperbaiki pengujian |
| `chore` | Pemeliharaan proyek atau konfigurasi |
| `perf` | Meningkatkan performa aplikasi |
| `build` | Perubahan sistem build atau dependency |
| `ci` | Perubahan konfigurasi CI/CD |
| `revert` | Membatalkan commit sebelumnya |

> Catatan: commit otomatis dari agent host session (checkpoint/turn) tidak dicatat di changelog ini karena bukan perubahan proyek.
