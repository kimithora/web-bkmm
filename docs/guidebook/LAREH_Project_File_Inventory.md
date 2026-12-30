# LAREH — Inventarisasi File Proyek

Dokumen ini dihasilkan dari audit aktual repository `web-bkmm` (audit 2026-04-08; verifikasi statistik 2026-12-29).

## Ruang Lingkup Audit
- **Baseline yang diaudit:** seluruh file yang ada **sebelum** output guidebook dibuat, yaitu **215 file** pada **49 folder**.
- **Dikecualikan dari hitung:** `.venv/`, `.git/`, `__pycache__/`, dan `staticfiles/` (artefak `collectstatic`).
- **Dihitung terpisah:** artefak runtime lokal `db.sqlite3` dan `media/`; konfigurasi Postman `.postman/` dan `postman/`.
- **Output guidebook:** **8 file** di `docs/guidebook/` dicantumkan pada bagian tersendiri agar tidak mencemari statistik source code yang diaudit.
- **Total seluruh file di workspace (termasuk guidebook):** 223 file pada 49 folder.

## Ringkasan Statistik (Baseline Source Code: 215 file)

| Metrik | Nilai |
|---|---:|
| Total file baseline (diaudit) | 215 |
| Total folder baseline (diaudit) | 49 |
| Total file Python | 145 |
| Python non-migrasi | 120 |
| Python migrasi | 25 |
| Template HTML | 31 |
| CSS | 2 |
| JavaScript | 1 |
| Markdown | 12 |
| Mermaid (.mmd) | 2 |
| YAML | 2 |
| File tanpa ekstensi | 3 |

## Statistik Berdasarkan Ekstensi (Baseline)

| Ekstensi | Jumlah | Keterangan |
|---|---:|---|
| `.py` | 145 | Backend Django, service, serializer, view, test, migrasi |
| `.html` | 31 | Template Django (server-rendered) |
| `.md` | 12 | Dokumentasi proyek |
| `.jpg` | 12 | Gambar media/static (termasuk upload galeri/laporan) |
| `(tanpa ekstensi)` | 3 | `LICENSE`, `.env`, `.gitignore` |
| `.yaml` | 2 | Konfigurasi Postman/workspace |
| `.mmd` | 2 | Diagram Mermaid (ERD/flow) |
| `.css` | 2 | Stylesheet (termasuk bundel besar + theme custom) |
| `.example` | 1 | Contoh environment (`.env.example`) |
| `.sqlite3` | 1 | Database SQLite lokal |
| `.txt` | 1 | Dependency (`requirements.txt`) |
| `.woff` | 1 | Font statis |
| `.woff2` | 1 | Font statis |
| `.js` | 1 | JavaScript (bundel besar berisi Bootstrap + custom script) |

## Statistik Berdasarkan Kategori (Baseline)

| Kategori | Jumlah |
|---|---:|
| Backend Python (non-migrasi) | 120 |
| Template HTML | 31 |
| Backend migration Python | 25 |
| Dokumentasi Markdown | 12 |
| Aset statis/media | 8 |
| Media upload (runtime/user content) | 6 |
| Konfigurasi environment/git | 3 |
| Postman config | 2 |
| Diagram Mermaid | 2 |
| CSS | 2 |
| Lisensi | 1 |
| Database SQLite | 1 |
| Dependency/teks | 1 |
| JavaScript | 1 |

## Statistik Python Non-Migrasi per App/Area

| Area | Jumlah file `.py` (non-migrasi) |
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

## Struktur Direktori (Aktual, ringkas)

```text
web-bkmm/
├── .postman/                  # Konfigurasi workspace Postman lokal
├── accounts/                  # App akun, profil, OTP, auth API, permission
│   ├── management/commands/   # seed_demo_users, send_test_email
│   └── migrations/
├── bookings/                  # App booking, status, review, sentimen
├── config/                    # Settings/URL/ASGI/WSGI Django
├── docs/                      # Dokumentasi proyek + guidebook
│   ├── guidebook/             # Output buku panduan teknis (8 file)
│   └── legal/
├── galleries/                 # App galeri album/foto
├── inventory/                 # Inventaris, reservasi, peminjaman kampus
│   ├── management/commands/   # seed_inventory_catalog
│   └── migrations/
├── media/                     # Upload runtime (bukti bayar, galeri, dll.)
├── packages/                  # App paket layanan
├── pages/                     # View web server-rendered
├── payments/                  # App pembayaran
├── postman/                   # Global Postman config
├── reports/                   # App laporan
├── schedules/                 # App grup seniman & jadwal
├── services/                  # App kategori/layanan
├── static/                    # Aset statis project (css/js/fonts)
├── staticfiles/               # Hasil collectstatic (dikecualikan)
├── templates/                 # Template Django
├── .env / .env.example        # Konfigurasi environment (jangan commit secret)
├── db.sqlite3                 # Database lokal
├── manage.py                  # Entrypoint Django
├── requirements.txt           # Dependency Python
├── README.md / ERD.mmd / ...  # Dokumen root
└── Terms and Conditions.md    # Sumber konten halaman terms
```

## Katalog File Penting (per area)

### Root
| Path | Fungsi |
|---|---|
| `.env` | Konfigurasi environment lokal (sensitif, jangan commit). |
| `.env.example` | Template konfigurasi environment. |
| `.gitignore` | Aturan file yang diabaikan Git. |
| `ERD.mmd` | Diagram ERD (dokumen referensi). |
| `LICENSE` | Lisensi proyek. |
| `README.md` | Dokumentasi umum proyek. |
| `Terms and Conditions.md` | Sumber markdown syarat & ketentuan. |
| `contributing.md` | Panduan kontribusi. |
| `copyright.md` | Catatan hak cipta. |
| `db.sqlite3` | Database SQLite lokal (data runtime). |
| `manage.py` | Entrypoint command Django. |
| `requirements.txt` | Daftar dependency Python. |
| `sistemflow.mmd` | Diagram alur sistem (dokumen referensi). |

### Backend Apps (non-migrasi)
| Path | Fungsi |
|---|---|
| `accounts/__init__.py` | Modul Python backend. |
| `accounts/admin.py` | Registrasi model ke Django Admin. |
| `accounts/apps.py` | Konfigurasi AppConfig. |
| `accounts/management/__init__.py` | Modul Python backend. |
| `accounts/management/commands/__init__.py` | Modul Python backend. |
| `accounts/management/commands/seed_demo_users.py` | Modul Python backend. |
| `accounts/management/commands/send_test_email.py` | Modul Python backend. |
| `accounts/models.py` | Definisi model ORM. |
| `accounts/permissions.py` | Permission class untuk akses API/role. |
| `accounts/serializers.py` | Serializer/validasi data API. |
| `accounts/services.py` | Business logic/service layer. |
| `accounts/signals.py` | Signal Django. |
| `accounts/test_otp.py` | Test otomatis. |
| `accounts/tests.py` | Test otomatis. |
| `accounts/throttles.py` | Modul Python backend. |
| `accounts/urls.py` | Routing URL. |
| `accounts/views.py` | View/API endpoint. |
| `bookings/__init__.py` | Modul Python backend. |
| `bookings/admin.py` | Registrasi model ke Django Admin. |
| `bookings/apps.py` | Konfigurasi AppConfig. |
| `bookings/models.py` | Definisi model ORM. |
| `bookings/permissions.py` | Permission class untuk akses API/role. |
| `bookings/sentiment.py` | Analisis sentimen leksikon ulasan. |
| `bookings/serializers.py` | Serializer/validasi data API. |
| `bookings/services.py` | Business logic/service layer. |
| `bookings/tests.py` | Test otomatis. |
| `bookings/urls.py` | Routing URL. |
| `bookings/views.py` | View/API endpoint. |
| `config/__init__.py` | Modul Python backend. |
| `config/asgi.py` | Entrypoint ASGI. |
| `config/settings.py` | Konfigurasi Django (env, DB, app, middleware, auth, email, static/media). |
| `config/urls.py` | Routing URL. |
| `config/wsgi.py` | Entrypoint WSGI deployment. |
| `galleries/__init__.py` | Modul Python backend. |
| `galleries/admin.py` | Registrasi model ke Django Admin. |
| `galleries/apps.py` | Konfigurasi AppConfig. |
| `galleries/models.py` | Definisi model ORM. |
| `galleries/permissions.py` | Permission class untuk akses API/role. |
| `galleries/serializers.py` | Serializer/validasi data API. |
| `galleries/services.py` | Business logic/service layer. |
| `galleries/tests.py` | Test otomatis. |
| `galleries/urls.py` | Routing URL. |
| `galleries/views.py` | View/API endpoint. |
| `inventory/__init__.py` | Modul Python backend. |
| `inventory/admin.py` | Registrasi model ke Django Admin. |
| `inventory/apps.py` | Konfigurasi AppConfig. |
| `inventory/management/__init__.py` | Modul Python backend. |
| `inventory/management/commands/__init__.py` | Modul Python backend. |
| `inventory/management/commands/seed_inventory_catalog.py` | Modul Python backend. |
| `inventory/models.py` | Definisi model ORM. |
| `inventory/permissions.py` | Permission class untuk akses API/role. |
| `inventory/serializers.py` | Serializer/validasi data API. |
| `inventory/services.py` | Business logic/service layer. |
| `inventory/tests.py` | Test otomatis. |
| `inventory/urls.py` | Routing URL. |
| `inventory/views.py` | View/API endpoint. |
| `packages/__init__.py` | Modul Python backend. |
| `packages/admin.py` | Registrasi model ke Django Admin. |
| `packages/apps.py` | Konfigurasi AppConfig. |
| `packages/models.py` | Definisi model ORM. |
| `packages/permissions.py` | Permission class untuk akses API/role. |
| `packages/serializers.py` | Serializer/validasi data API. |
| `packages/services.py` | Business logic/service layer. |
| `packages/tests.py` | Test otomatis. |
| `packages/urls.py` | Routing URL. |
| `packages/views.py` | View/API endpoint. |
| `pages/__init__.py` | Modul Python backend. |
| `pages/apps.py` | Konfigurasi AppConfig. |
| `pages/decorators.py` | Dekorator akses halaman. |
| `pages/helpers.py` | Helper utilitas. |
| `pages/test_campus_loan_access.py` | Test otomatis. |
| `pages/test_invoice.py` | Test otomatis. |
| `pages/test_review.py` | Test otomatis. |
| `pages/tests.py` | Test otomatis. |
| `pages/urls.py` | Routing URL. |
| `pages/views_auth.py` | View halaman autentikasi/beranda/terms. |
| `pages/views_customer.py` | View halaman customer/PIC. |
| `pages/views_invoice.py` | View cetak/download invoice PDF. |
| `pages/views_kelola.py` | View halaman panel kelola staf. |
| `payments/__init__.py` | Modul Python backend. |
| `payments/admin.py` | Registrasi model ke Django Admin. |
| `payments/apps.py` | Konfigurasi AppConfig. |
| `payments/models.py` | Definisi model ORM. |
| `payments/permissions.py` | Permission class untuk akses API/role. |
| `payments/serializers.py` | Serializer/validasi data API. |
| `payments/services.py` | Business logic/service layer. |
| `payments/tests.py` | Test otomatis. |
| `payments/urls.py` | Routing URL. |
| `payments/views.py` | View/API endpoint. |
| `reports/__init__.py` | Modul Python backend. |
| `reports/admin.py` | Registrasi model ke Django Admin. |
| `reports/apps.py` | Konfigurasi AppConfig. |
| `reports/models.py` | Definisi model ORM. |
| `reports/permissions.py` | Permission class untuk akses API/role. |
| `reports/serializers.py` | Serializer/validasi data API. |
| `reports/services.py` | Business logic/service layer. |
| `reports/tests.py` | Test otomatis. |
| `reports/urls.py` | Routing URL. |
| `reports/views.py` | View/API endpoint. |
| `schedules/__init__.py` | Modul Python backend. |
| `schedules/admin.py` | Registrasi model ke Django Admin. |
| `schedules/apps.py` | Konfigurasi AppConfig. |
| `schedules/models.py` | Definisi model ORM. |
| `schedules/permissions.py` | Permission class untuk akses API/role. |
| `schedules/serializers.py` | Serializer/validasi data API. |
| `schedules/services.py` | Business logic/service layer. |
| `schedules/tests.py` | Test otomatis. |
| `schedules/urls.py` | Routing URL. |
| `schedules/views.py` | View/API endpoint. |
| `services/__init__.py` | Modul Python backend. |
| `services/admin.py` | Registrasi model ke Django Admin. |
| `services/apps.py` | Konfigurasi AppConfig. |
| `services/models.py` | Definisi model ORM. |
| `services/permissions.py` | Permission class untuk akses API/role. |
| `services/serializers.py` | Serializer/validasi data API. |
| `services/services.py` | Business logic/service layer. |
| `services/tests.py` | Test otomatis. |
| `services/urls.py` | Routing URL. |
| `services/views.py` | View/API endpoint. |

### Templates HTML
| Path | Fungsi |
|---|---|
| `templates/auth/forgot_password.html` | Template halaman `forgot_password.html`. |
| `templates/auth/forgot_password_reset.html` | Template halaman `forgot_password_reset.html`. |
| `templates/auth/forgot_password_verify.html` | Template halaman `forgot_password_verify.html`. |
| `templates/auth/login.html` | Template halaman `login.html`. |
| `templates/auth/register.html` | Template halaman `register.html`. |
| `templates/auth/verify.html` | Template halaman `verify.html`. |
| `templates/base.html` | Template halaman `base.html`. |
| `templates/customer/booking.html` | Template halaman `booking.html`. |
| `templates/customer/campus_inventory.html` | Template halaman `campus_inventory.html`. |
| `templates/customer/campus_loans.html` | Template halaman `campus_loans.html`. |
| `templates/customer/catalog.html` | Template halaman `catalog.html`. |
| `templates/customer/galeri.html` | Template halaman `galeri.html`. |
| `templates/customer/galeri_detail.html` | Template halaman `galeri_detail.html`. |
| `templates/customer/order_detail.html` | Template halaman `order_detail.html`. |
| `templates/customer/orders.html` | Template halaman `orders.html`. |
| `templates/customer/profile.html` | Template halaman `profile.html`. |
| `templates/home.html` | Template halaman `home.html`. |
| `templates/invoices/invoice.html` | Template halaman `invoice.html`. |
| `templates/kelola/bookings.html` | Template halaman `bookings.html`. |
| `templates/kelola/campus_loans.html` | Template halaman `campus_loans.html`. |
| `templates/kelola/dashboard.html` | Template halaman `dashboard.html`. |
| `templates/kelola/galleries.html` | Template halaman `galleries.html`. |
| `templates/kelola/inventory.html` | Template halaman `inventory.html`. |
| `templates/kelola/packages.html` | Template halaman `packages.html`. |
| `templates/kelola/payments.html` | Template halaman `payments.html`. |
| `templates/kelola/reports.html` | Template halaman `reports.html`. |
| `templates/kelola/reviews.html` | Template halaman `reviews.html`. |
| `templates/kelola/schedules.html` | Template halaman `schedules.html`. |
| `templates/kelola/services.html` | Template halaman `services.html`. |
| `templates/kelola/users.html` | Template halaman `users.html`. |
| `templates/pages/terms.html` | Template halaman `terms.html`. |

### Static Assets
| Path | Fungsi |
|---|---|
| `static/css/fonts/bootstrap-icons.woff` | Aset statis frontend. |
| `static/css/fonts/bootstrap-icons.woff2` | Aset statis frontend. |
| `static/css/lareh-theme.css` | Aset statis frontend. |
| `static/css/style.css` | Aset statis frontend. |
| `static/js/script.js` | Aset statis frontend. |

### Dokumentasi & Diagram (Baseline)
| Path | Fungsi |
|---|---|
| `ERD.mmd` | Dokumen/diagram proyek. |
| `README.md` | Dokumen/diagram proyek. |
| `Terms and Conditions.md` | Dokumen/diagram proyek. |
| `contributing.md` | Dokumen/diagram proyek. |
| `copyright.md` | Dokumen/diagram proyek. |
| `docs/changelog.md` | Dokumen/diagram proyek. |
| `docs/deploy-pythonanywhere.md` | Dokumen/diagram proyek. |
| `docs/legal/SOURCE_CODE_POLICY.md` | Dokumen/diagram proyek. |
| `docs/legal/intelectual_property.md` | Dokumen/diagram proyek. |
| `docs/qa-checklist-lengkap.md` | Dokumen/diagram proyek. |
| `docs/qa-testing-guide.md` | Dokumen/diagram proyek. |
| `docs/rekomendasi-model-ai.md` | Dokumen/diagram proyek. |
| `docs/step.md` | Dokumen/diagram proyek. |
| `sistemflow.mmd` | Dokumen/diagram proyek. |

### Output Guidebook (dihitung terpisah)
| Path | Fungsi |
|---|---|
| `docs/guidebook/LAREH_Database_ERD.mmd` | Diagram ERD dari model aktual. |
| `docs/guidebook/LAREH_Developer_Quick_Guide.md` | Panduan cepat developer. |
| `docs/guidebook/LAREH_Feature_Code_Mapping.md` | Pemetaan fitur ke template/JS/Python/model/URL. |
| `docs/guidebook/LAREH_Project_File_Inventory.md` | Inventarisasi dan statistik file (dokumen ini). |
| `docs/guidebook/LAREH_System_Architecture.mmd` | Diagram arsitektur sistem aktual. |
| `docs/guidebook/LAREH_Technical_Project_Guidebook.docx` | Buku panduan teknis utama (format DOCX). |
| `docs/guidebook/LAREH_Technical_Project_Guidebook.pdf` | Buku panduan teknis utama (format PDF, opsional). |
| `docs/guidebook/LAREH_Technical_Project_Guidebook.md` | Buku panduan teknis utama (17 bab, Markdown). |

### Konfigurasi / Postman / Runtime Data
| Path | Fungsi |
|---|---|
| `.env` | Environment lokal (sensitif). |
| `.env.example` | Template environment. |
| `.gitignore` | Aturan ignore Git. |
| `.postman/resources.yaml` | Konfigurasi Postman. |
| `db.sqlite3` | Database SQLite lokal. |
| `media/inventory/baju-adat-padang-kota.jpg` | File media upload runtime. |
| `media/inventory/baju-adat-sungayang.jpg` | File media upload runtime. |
| `media/inventory/baju-kuruang-tanduk.jpg` | File media upload runtime. |
| `media/inventory/baju-penari-laki-laki.jpg` | File media upload runtime. |
| `media/inventory/baju-penari-perempuan.jpg` | File media upload runtime. |
| `media/inventory/baju-pesilat-laki-laki.jpg` | File media upload runtime. |
| `postman/globals/workspace.globals.yaml` | Konfigurasi Postman. |
| `requirements.txt` | Dependency Python. |

## Catatan Akurasi
- Jumlah file baseline dihitung langsung dari filesystem aktual dengan pengecualian yang disebutkan; output `docs/guidebook/` tidak ikut dalam hitungan baseline agar statistik source code stabil.
- File `static/js/script.js` dan `static/css/style.css` berukuran besar; berdasarkan inspeksi isi, keduanya berisi bundel aset frontend (termasuk Bootstrap/Bootstrap Icons) dan juga skrip/style custom project. Audit ini mencatatnya apa adanya.
- `db.sqlite3` dan `media/` adalah artefak data lokal saat runtime, bukan source code aplikasi.
- Tidak ada credential/secret yang dicantumkan dari `.env`; hanya keberadaan berkasnya yang dicatat.
