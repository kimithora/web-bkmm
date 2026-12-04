# Progress web-bkmm

Tanggal: 30 November 2026, Kontributor: **Kimithora**

## Sudah dibuat

- Virtual environment `.venv` menggunakan Python 3.12.
- Kerangka awal proyek Django: `backend/manage.py` dan konfigurasi di `backend/config/`.
- Django terpasang (Django 6.1.3).
- Membuat alur sistem.
- Gitignore.

## Baru dibuat hari ini

- `README.md` berisi cara menjalankan proyek pada port 8100.
- `progress.md` untuk mencatat progress proyek.
- `sistemflow.mmd` untuk alur sistem projek.
- `.gitignore` yang berisi item yang bakal di ignore saat push ke repository.


# Conventional Commit Types
untuk melakukan commit pada repository [web-bkmm](https://github.com/kimithora/web-bkmm) kedepannya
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

tanggal : 30 November 2026, kontributor: **olpie-8**

# yg udah dibuat
- akun git

---

## 4 Desember 2026 — Scaffolding struktur proyek

### Yang dikerjakan

- Memindahkan `manage.py` dan folder `config/` ke `backend/` agar sesuai struktur
  pada spesifikasi proyek.
- Membuat sembilan aplikasi Django di dalam `backend/`:
  `accounts`, `services`, `packages`, `bookings`, `schedules`, `inventory`,
  `payments`, `galleries`, dan `reports`.
- Menambahkan file pendukung pada setiap aplikasi: `serializers.py`, `urls.py`,
  `permissions.py`, dan `services.py` (masih berupa kerangka).
- Mendaftarkan seluruh aplikasi lokal ke `INSTALLED_APPS` di
  `backend/config/settings.py`.
- Menambahkan `backend/requirements.txt`.
- Membuat scaffold frontend:
  - `frontend/index.html` (landing page dasar dengan Bootstrap 5).
  - `frontend/assets/css/style.css`.
  - `frontend/assets/js/main.js`.
  - Folder `frontend/pages/auth`, `frontend/pages/customer`,
    `frontend/pages/admin`, `frontend/components`,
    `frontend/assets/images`, dan `frontend/assets/icons`.
- Memperbarui `.gitignore` untuk `backend/media/` dan `backend/staticfiles/`.
- Memperbarui `README.md` sesuai struktur dan cara menjalankan proyek yang baru.
- Aplikasi `akun` lama diganti dengan aplikasi `accounts` agar sesuai penamaan
  pada spesifikasi.

### Hasil pengujian

Perintah berikut dijalankan dari folder `backend`:

```powershell
..\.venv\Scripts\python.exe manage.py check
```

Hasil:

```text
System check identified no issues (0 silenced).
```

### Catatan penting

- Migrasi database **belum dijalankan**.
- Custom user model (`accounts.User`) belum dibuat. Jangan menjalankan
  `makemigrations`/`migrate` sebelum custom user model dan `AUTH_USER_MODEL`
  dikonfigurasi, agar Django tidak membuat tabel `auth_user` bawaan.
- Seluruh aplikasi masih berupa kerangka. Model, serializer, view, permission,
  dan business logic belum diisi.
- `backend/db.sqlite3` akan terbentuk setelah migrasi pertama.

### Langkah berikutnya

1. Membuat custom user model `accounts.User` dengan role Customer, Admin, dan
   Superadmin.
2. Mengatur `AUTH_USER_MODEL` di `backend/config/settings.py`.
3. Mengonfigurasi Django REST Framework dan membuat endpoint API pertama.
4. Menjalankan migrasi awal dan membuat superuser.
5. Melanjutkan ke Tahap 2 — Authentication.
