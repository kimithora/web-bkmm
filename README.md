# WEB-BKMM — LAREH

**Sistem Informasi Layanan dan Manajemen Kebudayaan BKMM Jawa Barat**

*“Sakali Aie Gadang, Sakali Tapian Baraliah.”*

Proyek ini memisahkan backend Django (REST API) dan frontend statis (HTML, CSS, JavaScript, Bootstrap 5) dalam satu repository.

## Daftar Isi

- [Project Overview](#1-project-overview)
- [Project Structure](#2-project-structure)
- [Team & Responsibilities](#3-team--responsibilities)
- [Installation & Setup](#4-installation--setup)
- [Database Migration](#5-database-migration)
- [Django Applications](#6-django-applications)
- [Roadmap](#7-roadmap)
- [Git & Contribution Guidelines](#8-git--contribution-guidelines)
- [Project Documentation](#9-project-documentation)

## 1. Project Overview

### Status Proyek

Saat ini berada pada **Tahap 2 — Backend & Autentikasi**.

Sudah diimplementasikan (backend):

- Proyek Django di `backend/` dengan konfigurasi `config/`, Django REST Framework, dan CORS.
- Sembilan aplikasi Django lengkap dengan model, serializer, viewset API, permission, dan registrasi Django admin: `accounts`, `services`, `packages`, `bookings`, `schedules`, `inventory`, `payments`, `galleries`, dan `reports`.
- Custom user model `accounts.User` dengan empat role: `superadmin`, `admin_bkmm`, `client`, dan `pic_kampus` (profil satu-satu `UserProfile` dibuat otomatis untuk semua role).
- Autentikasi berbasis token DRF: registrasi publik (hanya `client`/`pic_kampus`), login dengan username atau email, logout, profil (`/me`), ganti password, dan manajemen user khusus staf.
- Migrasi awal kesembilan aplikasi sudah dibuat dan dijalankan (`makemigrations` + `migrate`); database lokal terisi akun demo lewat `python manage.py seed_demo_users` (khusus development).
- Pemeriksaan konfigurasi Django berhasil (`manage.py check`) dan 31 test otomatis lolos (jalankan dari folder `backend`: `python manage.py test`).

Frontend masih berupa halaman dasar `index.html`; integrasi halaman frontend ke API backend adalah tahap berikutnya.

> **Penting:** Akun demo hasil `seed_demo_users` hanya untuk development lokal. Untuk production, buat akun lewat `createsuperuser` dan endpoint manajemen user (khusus superadmin).

### Teknologi

| Bagian                | Teknologi                                                         |
| --------------------- | ----------------------------------------------------------------- |
| Backend               | Python 3.12, Django 6.1.3                                         |
| API (rencana)         | Django REST Framework                                             |
| Database              | SQLite3 (`backend/db.sqlite3`)                                    |
| Frontend              | HTML5, CSS3, JavaScript Vanilla, Bootstrap 5.3.3, Bootstrap Icons |
| Autentikasi (rencana) | Django Authentication, custom user model, Google OAuth            |
| Penyimpanan file      | Local media storage                                               |

Dependency backend saat ini tercatat di `backend/requirements.txt` (Django, Django REST Framework, django-cors-headers, Pillow).

### Autentikasi & Role (Backend)

Login memakai token DRF: kirim header `Authorization: Token <token>` pada request berikutnya.

| Endpoint | Akses | Keterangan |
| --- | --- | --- |
| `POST /api/auth/register/` | Publik | Role hanya `client` / `pic_kampus` (PIC wajib mengisi `campus_name`); akun dibuat **nonaktif**, OTP verifikasi dikirim ke email |
| `POST /api/auth/verify-registration/` | Publik | Body `{username_or_email, otp}` → memverifikasi OTP dan mengaktifkan akun |
| `POST /api/auth/resend-registration-otp/` | Publik | Body `{email}` → kirim ulang OTP registrasi (cooldown 60 detik) |
| `POST /api/auth/forgot-password/` | Publik | Body `{email}` → OTP reset password dikirim; respons selalu generik (anti-enumeration) |
| `POST /api/auth/verify-password-reset-otp/` | Publik | Body `{email, otp}` → mengembalikan `reset_token` sekali pakai (berlaku 10 menit) |
| `POST /api/auth/confirm-password-reset/` | Publik | Body `{reset_token, new_password}` → password baru berlaku, semua token lama dicabut |
| `POST /api/auth/resend-password-reset-otp/` | Publik | Body `{email}` → kirim ulang OTP reset (cooldown 60 detik) |
| `POST /api/auth/login/` | Publik | Body `{username_or_email, password}` → mengembalikan `{token, user}` (tanpa OTP) |
| `POST /api/auth/logout/` | Semua user login | Menghapus token aktif |
| `GET/PATCH /api/auth/me/` | Semua user login | Melihat/mengubah profil sendiri (role tidak dapat diubah) |
| `POST /api/auth/change-password/` | Semua user login | Setelah berhasil, semua token dicabut (login ulang) |
| `GET/POST/PATCH/DELETE /api/auth/users/` | Superadmin & admin BKMM | Admin BKMM hanya mengelola `client`/`pic_kampus`; pembuatan user baru khusus superadmin |

Role menentukan flag Django: `superadmin` menjadi `is_superuser` + `is_staff`, `admin_bkmm` menjadi `is_staff`, sedangkan `client` dan `pic_kampus` keduanya `False`. Akun `superadmin`/`admin_bkmm` tidak dapat dibuat lewat registrasi publik.

**Alur OTP email:** OTP numerik 6 digit berlaku 5 menit, maksimal 5 percobaan salah, sekali pakai, dan hanya disimpan sebagai digest HMAC-SHA256 (bukan plaintext). Register wajib OTP → login tetap memakai password → lupa password wajib OTP → ganti password wajib memasukkan password lama yang benar. Aktivitas keamanan tercatat di `SecurityAuditLog` (Django admin).

**Konfigurasi email agar OTP masuk ke inbox asli:** salin `backend/.env.example` menjadi `backend/.env` (file `.env` di-gitignore, jangan di-commit) dan isi kredensial SMTP-nya. Cara termudah memakai Gmail SMTP: aktifkan 2-Step Verification, buat **App Password** (16 karakter, bukan password akun biasa), lalu isi `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD`, dan `DJANGO_DEFAULT_FROM_EMAIL` (samakan dengan Gmail pengirim) di `backend/.env`, restart server, dan verifikasi dengan `python manage.py send_test_email email@tujuan`. Tanpa kredensial SMTP, email development hanya tampil di console server. Semua variabel email dapat pula di-set langsung di environment (`DJANGO_EMAIL_*`).

## 2. Project Structure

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

Setiap aplikasi Django memiliki file dasar: `models.py`, `views.py`, `admin.py`, `apps.py`, `tests.py`, serta file pendukung `serializers.py`, `urls.py`, `permissions.py`, dan `services.py`. Isinya masih berupa kerangka dan akan diisi sesuai tahapan pengembangan.

## 3. Team & Responsibilities

### Dokumentasi Tim Pengembangan

Versi Dokumen: 1.0 · Tanggal: 5 Desember 2026

- **Proyek:** LAREH – Sistem Informasi Layanan dan Manajemen Kebudayaan BKMM Jawa Barat
- **Organisasi:** Badan Kesatuan Mahasiswa Minang Jawa Barat (BKMM Jabar)
- **Tagline:** *Sakali Aie Gadang, Sakali Tapian Baraliah.*
- **Jumlah Anggota:** 3 Orang
- **Tim Pengembang:** Kimi, Oliv, dan Yana

#### 3.1 Pendahuluan

Dalam proses pengembangan sistem LAREH, diperlukan pembagian tugas dan tanggung jawab yang terstruktur agar setiap anggota tim memiliki ruang lingkup pekerjaan yang jelas. Pembagian ini bertujuan untuk memastikan seluruh aspek pengembangan sistem, mulai dari perencanaan, perancangan, implementasi, pengujian, hingga dokumentasi, dapat dilaksanakan secara sistematis.

Tim pengembangan LAREH terdiri atas tiga orang dengan tanggung jawab yang berbeda, tetapi saling terintegrasi. Pembagian peran dilakukan berdasarkan fokus keahlian, tingkat penguasaan teknis, serta kebutuhan pengembangan sistem.

Struktur tim dibentuk dengan mempertimbangkan keseimbangan beban kerja dan efektivitas kolaborasi. Setiap anggota memiliki tanggung jawab utama masing-masing, tetapi tetap diwajibkan memahami proses kerja anggota lainnya agar pengembangan sistem tidak bergantung sepenuhnya pada satu individu.

#### 3.2 Struktur Organisasi Tim

Struktur tim pengembangan LAREH terdiri atas tiga posisi utama:

1. **Kimi — Technical Lead & Backend Engineer**
2. **Oliv — Frontend Developer & UI/UX Designer**
3. **Yana — System Analyst & Quality Assurance Engineer**

Ketiga posisi tersebut memiliki keterkaitan dalam siklus pengembangan perangkat lunak. Technical Lead bertanggung jawab terhadap fondasi dan implementasi teknis sistem, Frontend Developer bertanggung jawab terhadap antarmuka dan pengalaman pengguna, sedangkan System Analyst bertanggung jawab terhadap analisis kebutuhan, pemodelan proses bisnis, dan pengujian kualitas sistem.

#### 3.3 Pembagian Tugas dan Tanggung Jawab

##### Kimi — Technical Lead & Backend Engineer

**Fokus utama:** Arsitektur sistem, backend development, database management, pengembangan API, integrasi sistem, dan pengelolaan repository.

Kimi bertanggung jawab sebagai pemimpin teknis yang mengarahkan proses pengembangan dari sisi implementasi dan infrastruktur perangkat lunak. Peran ini mencakup pengambilan keputusan teknis, pengembangan komponen backend, serta memastikan seluruh bagian sistem dapat berkomunikasi dengan baik.

| Bidang                      | Tanggung Jawab                                                                                            |
| --------------------------- | --------------------------------------------------------------------------------------------------------- |
| Technical Leadership        | Menentukan arsitektur sistem, standar coding, struktur proyek, dan keputusan teknis.                      |
| Backend Development         | Mengembangkan Django, business logic, autentikasi, dan otorisasi pengguna.                                |
| Database Management         | Merancang database SQLite3, ERD teknis, relasi tabel, serta implementasi Django ORM.                      |
| API Development             | Mengembangkan REST API, endpoint, serializer, validasi, dan pengelolaan respons API.                      |
| API Integration             | Mengelola integrasi frontend dengan backend serta memastikan pertukaran data berjalan sesuai spesifikasi. |
| Git & Repository Management | Mengelola repository utama, branch, Pull Request, proses merge, dan code review.                          |
| Deployment                  | Mengelola konfigurasi backend dan proses deployment aplikasi.                                             |
| Technical Documentation     | Menyusun dokumentasi arsitektur, konfigurasi teknis, API, dan struktur backend.                           |

**Hasil pekerjaan yang diharapkan:**

- Arsitektur dan struktur backend sistem.
- Database dan relasi antartabel.
- REST API beserta dokumentasinya.
- Sistem autentikasi dan otorisasi.
- Integrasi frontend dan backend.
- Repository yang terorganisasi.
- Konfigurasi deployment aplikasi.

##### Oliv — Frontend Developer & UI/UX Designer

**Fokus utama:** Perancangan antarmuka, pengalaman pengguna, implementasi frontend, dan pengujian tampilan.

Oliv bertanggung jawab terhadap pengembangan sisi visual dan interaksi pengguna pada sistem LAREH. Peran ini memastikan bahwa sistem memiliki tampilan yang konsisten, mudah digunakan, responsif, dan sesuai dengan identitas visual yang telah ditentukan.

| Bidang                | Tanggung Jawab                                                                        |
| --------------------- | ------------------------------------------------------------------------------------- |
| UI/UX Design          | Membuat wireframe, prototype, layout, dan design system.                              |
| Frontend Development  | Mengembangkan antarmuka menggunakan HTML, CSS, JavaScript, dan Bootstrap.             |
| Component Development | Membuat navbar, sidebar, form, modal, tabel, tombol, dan komponen antarmuka lainnya.  |
| Responsive Design     | Memastikan tampilan website dapat menyesuaikan berbagai ukuran layar dan perangkat.   |
| Frontend Interaction  | Mengembangkan navigasi, interaksi pengguna, validasi tampilan, dan perilaku komponen. |
| Frontend Testing      | Memeriksa tampilan, responsivitas, konsistensi desain, dan fungsi antarmuka.          |
| Git & Version Control | Mengelola branch pribadi, commit, push, pull, dan Pull Request.                       |
| UI Documentation      | Mendokumentasikan desain, komponen antarmuka, dan standar visual.                     |

**Hasil pekerjaan yang diharapkan:**

- Wireframe dan prototype antarmuka.
- Design system dan panduan visual.
- Halaman frontend website.
- Komponen UI yang dapat digunakan kembali.
- Tampilan responsif.
- Implementasi interaksi pengguna.
- Dokumentasi desain dan antarmuka.

##### Yana — System Analyst & Quality Assurance Engineer

**Fokus utama:** Analisis kebutuhan, pemodelan sistem, pengujian fungsional, pengendalian kualitas, dan dokumentasi proyek.

Yana bertanggung jawab memastikan sistem yang dikembangkan sesuai dengan kebutuhan pengguna dan proses bisnis BKMM Jawa Barat. Peran ini dimulai dari identifikasi kebutuhan hingga pengujian sistem untuk memastikan setiap fitur berjalan sesuai dengan spesifikasi.

| Bidang                  | Tanggung Jawab                                                              |
| ----------------------- | --------------------------------------------------------------------------- |
| System Analysis         | Menganalisis kebutuhan pengguna dan proses bisnis BKMM Jawa Barat.          |
| Requirement Engineering | Menyusun kebutuhan fungsional dan nonfungsional sistem.                     |
| System Modeling         | Membuat Use Case Diagram, Activity Diagram, dan dokumentasi alur sistem.    |
| Quality Assurance       | Menyusun test case dan melakukan functional testing.                        |
| Integration Testing     | Menguji kesesuaian interaksi antarkomponen sistem.                          |
| Bug Reporting           | Mencatat, mengelompokkan, memprioritaskan, dan melaporkan kesalahan sistem. |
| Project Management      | Mengelola timeline, milestone, pembagian progres, dan pemantauan pekerjaan. |
| Documentation           | Menyusun dokumentasi sistem, panduan instalasi, dan user manual.            |
| Git & Version Control   | Mengelola branch pribadi, commit, push, pull, dan Pull Request.             |

**Hasil pekerjaan yang diharapkan:**

- Dokumen kebutuhan sistem (Software Requirements Specification).
- Use Case Diagram dan Activity Diagram.
- Dokumentasi alur proses bisnis.
- Test case dan test scenario.
- Laporan hasil pengujian.
- Dokumentasi bug dan evaluasi sistem.
- Timeline dan laporan perkembangan proyek.
- Panduan instalasi serta user manual.

#### 3.4 Pembagian Kepemilikan dan Wewenang

Untuk menghindari tumpang tindih tanggung jawab, setiap bidang memiliki penanggung jawab utama.

| Komponen                    | Penanggung Jawab | Kolaborator |
| --------------------------- | ---------------- | ----------- |
| Arsitektur Sistem           | Kimi             | Oliv, Yana  |
| Backend Development         | Kimi             | Yana        |
| Database Management         | Kimi             | Yana        |
| REST API Development        | Kimi             | Yana        |
| API Integration             | Kimi             | Oliv        |
| UI/UX Design                | Oliv             | Kimi        |
| Frontend Development        | Oliv             | Kimi        |
| Responsive Design           | Oliv             | Yana        |
| System Analysis             | Yana             | Kimi, Oliv  |
| Requirement Engineering     | Yana             | Kimi, Oliv  |
| System Modeling             | Yana             | Kimi        |
| Quality Assurance           | Yana             | Kimi, Oliv  |
| Integration Testing         | Yana             | Kimi, Oliv  |
| Git & Repository Management | Kimi             | Oliv, Yana  |
| Project Management          | Yana             | Kimi, Oliv  |
| Deployment                  | Kimi             | Oliv, Yana  |
| Technical Documentation     | Kimi             | —           |
| UI Documentation            | Oliv             | —           |
| System Documentation        | Yana             | Kimi, Oliv  |

**Catatan:** Penanggung jawab utama merupakan pihak yang memastikan pekerjaan selesai dan memenuhi standar. Kolaborator tetap dapat memberikan masukan, melakukan pemeriksaan, atau membantu penyelesaian pekerjaan.

#### 3.5 Pembagian Tanggung Jawab Git dan Version Control

Pengelolaan Git dan GitHub menjadi tanggung jawab bersama seluruh anggota tim. Meskipun Kimi memegang kendali utama repository, Oliv dan Yana tetap memiliki kewajiban untuk memahami serta menerapkan version control dalam pekerjaan masing-masing.

**Kimi:**

- Mengelola repository utama GitHub.
- Menentukan struktur dan strategi branching.
- Menjaga konsistensi branch `main`, `test`, `fix` dan `develop`.
- Melakukan code review.
- Mengelola Pull Request dan proses merge.
- Menyelesaikan konflik integrasi kode.
- Memastikan kualitas kode sebelum digabungkan ke branch utama.

**Oliv:**

- Menggunakan branch `test` dan `fix` untuk pengembangan frontend.
- Melakukan commit secara terstruktur.
- Melakukan push dan pull sesuai alur kerja.
- Membuat Pull Request untuk perubahan frontend.
- Memastikan perubahan tidak mengganggu komponen lainnya.

**Yana:**

- Menggunakan branch `test` dan `fix` untuk pekerjaan analisis dan dokumentasi.
- Melakukan commit dan push terhadap perubahan dokumentasi.
- Mengelola Pull Request.
- Memantau progres pekerjaan melalui GitHub.
- Membantu memastikan setiap pekerjaan terdokumentasi dan dapat ditelusuri.

Seluruh anggota wajib mengikuti standar penamaan branch, format commit, dan prosedur Pull Request yang telah ditetapkan oleh Technical Lead.

#### 3.6 Alur Kolaborasi Pengembangan Sistem

Proses pengembangan LAREH dilakukan melalui tahapan yang saling berkaitan.

1. **Analisis Kebutuhan:** Yana mengidentifikasi kebutuhan pengguna dan proses bisnis BKMM, kemudian mendiskusikannya bersama Kimi dan Oliv.
2. **Perancangan Sistem:** Yana menyusun model dan alur sistem, Kimi merancang struktur teknis dan database, sedangkan Oliv merancang antarmuka.
3. **Pengembangan Backend:** Kimi mengembangkan database, business logic, autentikasi, dan REST API.
4. **Pengembangan Frontend:** Oliv mengimplementasikan desain menjadi halaman website dan komponen antarmuka.
5. **Integrasi Sistem:** Kimi mengelola integrasi frontend dan backend dengan berkoordinasi bersama Oliv.
6. **Pengujian Sistem:** Yana menguji fitur, alur penggunaan, dan integrasi sistem. Kimi dan Oliv bertanggung jawab memperbaiki bug sesuai bidang masing-masing.
7. **Evaluasi dan Dokumentasi:** Yana menyusun laporan pengujian dan dokumentasi pengguna, Oliv memperbarui dokumentasi UI, sedangkan Kimi memperbarui dokumentasi teknis.
8. **Deployment:** Kimi mengelola proses deployment dengan dukungan anggota lainnya.

## 4. Installation & Setup

### Prasyarat

- Windows dengan PowerShell.
- Python 3.12.
- Git.
- Visual Studio Code (disarankan).
- Browser modern.

### Persiapan Pertama Kali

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

### Menjalankan Server

```powershell
.\.venv\Scripts\Activate.ps1
cd backend
python manage.py runserver 8100
```

Buka [http://127.0.0.1:8100/](http://127.0.0.1:8100/?utm_source=chatgpt.com).

Untuk melihat scaffold frontend secara terpisah, dari folder root jalankan:

```powershell
python -m http.server 5500 --directory frontend
```

Lalu buka [http://127.0.0.1:5500/](http://127.0.0.1:5500/?utm_source=chatgpt.com).

### Pemeriksaan Konfigurasi

```powershell
cd backend
python manage.py check
```

Hasil yang diharapkan:

```text
System check identified no issues (0 silenced).
```

## 5. Database Migration

Sudah dijalankan untuk seluruh aplikasi. Untuk clone baru, jalankan dari folder `backend`:

1. Aktifkan virtual environment dan instal dependency (`python -m pip install -r requirements.txt`).
2. Jalankan `python manage.py migrate` (custom user model `accounts.User` sudah terdaftar sebagai `AUTH_USER_MODEL`).
3. Opsional, isi akun demo development: `python manage.py seed_demo_users`.

## 6. Django Applications

| Aplikasi    | Tanggung Jawab                            |
| ----------- | ----------------------------------------- |
| `accounts`  | User, profil pelanggan, role, autentikasi |
| `services`  | Kategori dan layanan                      |
| `packages`  | Paket bundle dan komposisi layanan        |
| `bookings`  | Pemesanan, item pesanan, riwayat status   |
| `schedules` | Grup tari/musik, anggota, jadwal          |
| `inventory` | Kategori inventaris, barang, reservasi    |
| `payments`  | Pembayaran DP dan bukti pembayaran        |
| `galleries` | Galeri kegiatan                           |
| `reports`   | Laporan operasional                       |

## 7. Roadmap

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

## 8. Git & Contribution Guidelines

### Konvensi Commit

Gunakan tipe commit konvensional (`feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`, `perf`, `build`, `ci`, `revert`). Daftar lengkapnya ada di `progress.md`.

### Repository Branch

| Branch    | Fungsi                             |
| --------- | ---------------------------------- |
| `main`    | Menyimpan versi stabil proyek      |
| `develop` | Branch integrasi pengembangan      |
| `fix`     | Menangani perbaikan bug            |
| `test`    | Menangani pengujian dan eksperimen |

### Ketentuan Kontribusi

- Jangan melakukan perubahan langsung pada `main`.
- Gunakan `develop` sebagai branch integrasi utama.
- Perubahan dari `fix` dan `test` harus ditinjau sebelum digabungkan ke `develop`.
- Perubahan yang sudah stabil dapat diajukan dari `develop` menuju `main`.
- Hindari melakukan force push pada branch bersama.

### Development Workflow

Sebelum mulai bekerja:

```bash
git switch develop
git pull origin develop
```

Jika mengerjakan perbaikan bug:

```bash
git switch fix
git pull origin fix
```

Jika mengerjakan pengujian:

```bash
git switch test
git pull origin test
```

Setelah melakukan perubahan:

```bash
git status
git add .
git commit -m "fix: correct booking validation"
git push origin fix
```

Sesuaikan branch dan jenis commit dengan pekerjaan yang dilakukan.

### Commit Convention

Gunakan format Conventional Commits:

```text
<type>: <description>
```

| Type       | Penggunaan                                           |
| ---------- | ---------------------------------------------------- |
| `feat`     | Menambahkan fitur baru                               |
| `fix`      | Memperbaiki bug                                      |
| `docs`     | Mengubah dokumentasi                                 |
| `style`    | Perubahan format atau tampilan tanpa mengubah logika |
| `refactor` | Merapikan struktur kode                              |
| `test`     | Menambahkan atau memperbaiki pengujian               |
| `chore`    | Konfigurasi dan pemeliharaan proyek                  |

Contoh:

```bash
git commit -m "feat: add costume rental feature"
git commit -m "fix: resolve booking validation"
git commit -m "docs: update project documentation"
git commit -m "chore: update dependencies"
```

Gunakan deskripsi commit yang singkat, jelas, dan menggambarkan perubahan.

### Pull Request Guidelines

Setiap perubahan yang akan digabungkan ke branch lain harus melalui Pull Request.

Ketentuan:

1. Pastikan perubahan sudah diuji.
2. Pastikan tidak terdapat konflik yang belum diselesaikan.
3. Berikan judul Pull Request yang jelas.
4. Jelaskan perubahan yang dilakukan.
5. Sertakan informasi pengujian.
6. Tunggu pemeriksaan anggota tim sebelum melakukan merge.

Alur penggabungan:

```text
fix  ──────┐
           ├──> develop ───> main
test ──────┘
```

### Code Guidelines

- Gunakan penamaan variabel dan fungsi yang deskriptif.
- Ikuti konvensi penulisan Python dan Django.
- Hindari duplikasi kode yang tidak diperlukan.
- Jangan mengunggah file rahasia seperti `.env`.
- Jangan mengunggah virtual environment.
- Pastikan aplikasi dapat dijalankan sebelum mengajukan Pull Request.

### Reporting Issues

Jika menemukan bug atau memiliki usulan fitur:

- Gunakan GitHub Issues.
- Berikan judul yang spesifik.
- Jelaskan masalah atau kebutuhan.
- Sertakan langkah reproduksi jika melaporkan bug.

## 9. Project Documentation

Dokumentasi tambahan proyek:

- `progress.md` — Perkembangan dan tahapan pengerjaan proyek.
- `docs/rekomendasi-model-ai.md` — Katalog model ML/DL/NLP beserta tier, spesifikasi Tier S, arsitektur integrasi, dan roadmap.
- `docs/qa-testing-guide.md` — Panduan pengujian QA (kasus uji manual, matriks role, dan template laporan bug).
- `sistemflow.mmd` — Diagram alur sistem.
- `backend/requirements.txt` — Dependency backend.

**WEB-BKMM / LAREH**

*Dikembangkan untuk mendukung layanan, manajemen kebudayaan, dan kolaborasi BKMM Jawa Barat.*