# LAREH — Developer Quick Guide

Panduan cepat untuk developer baru yang akan melanjutkan proyek WEB-BKMM / LAREH.

## 1. Ringkasan Cepat
- **Stack:** Django 6.1.3 + Django REST Framework + SQLite + Django Templates + Bootstrap/CSS/JS statis.
- **Tipe aplikasi:** Monolitik server-rendered, dengan API REST di `/api/*`.
- **DB lokal:** `db.sqlite3` (SQLite).
- **Auth:** Custom user `accounts.User` (role: `superadmin`, `admin_bkmm`, `client`, `pic_kampus`), session web + token DRF.

## 2. Setup Lokal (Windows PowerShell)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env  # lalu isi nilai seperlunya
python manage.py migrate
python manage.py runserver 8100
```
Buka `http://127.0.0.1:8100/`.

## 3. Perintah Penting
```powershell
python manage.py check
python manage.py test
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo_users      # khusus dev
python manage.py seed_inventory_catalog
python manage.py collectstatic
```

## 4. Peta Cepat Kode
| Mau ubah apa | Lokasi |
|---|---|
| Setting/env/DB/email/static | `config/settings.py` |
| Root URL | `config/urls.py` |
| URL halaman web | `pages/urls.py` |
| Login/register/OTP web | `pages/views_auth.py`, `templates/auth/` |
| Halaman customer | `pages/views_customer.py`, `templates/customer/` |
| Panel kelola staf | `pages/views_kelola.py`, `templates/kelola/` |
| Guard akses halaman | `pages/decorators.py` |
| Model user/OTP/profil | `accounts/models.py` |
| Logika OTP email | `accounts/services.py` |
| Booking/review/sentimen | `bookings/models.py`, `bookings/views.py`, `bookings/sentiment.py` |
| Inventaris/peminjaman kampus | `inventory/models.py`, `pages/views_customer.py`, `pages/views_kelola.py` |
| Pembayaran | `payments/models.py`, `payments/views.py` |
| CSS utama | `static/css/style.css`, `static/css/lareh-theme.css` |
| JS utama | `static/js/script.js` |

## 5. Cara Menambah Fitur
1. **Model/data:** ubah `app/models.py` -> `makemigrations` -> `migrate`.
2. **Logic:** tambah fungsi/class di `pages/views_*.py` (web) atau `app/views.py` (API).
3. **Routing:** daftarkan di `pages/urls.py` atau `app/urls.py`.
4. **UI:** tambah template di `templates/` dan link dari menu (`templates/base.html`).
5. **Akses:** pakai decorator (`pages/decorators.py`) atau DRF permission.
6. **Test:** tambah `tests.py` / `test_*.py`, lalu jalankan `manage.py test`.

## 6. Pola Alur Web
`URL -> pages view -> ORM/service -> template render -> HTML response`

## 7. Pola Alur API
`/api/... -> DRF ViewSet/APIView -> serializer + permission -> ORM -> JSON`

## 8. Catatan Penting
- Jangan commit `.env` atau secret.
- `db.sqlite3`, `media/`, `staticfiles/` adalah data/artefak lokal; perlakukan hati-hati.
- `script.js` dan `style.css` saat ini berukuran bundel besar (tercampur vendor+custom) — edit dengan hati-hati.
- Campus loan punya model + UI web, tapi belum ada endpoint API DRF khusus.
- Sentimen ulasan saat ini rule-based (`bookings/sentiment.py`), bukan model ML.

## 9. Referensi Dokumen
- `docs/guidebook/LAREH_Technical_Project_Guidebook.md`
- `docs/guidebook/LAREH_Project_File_Inventory.md`
- `docs/guidebook/LAREH_Feature_Code_Mapping.md`
- `docs/deploy-pythonanywhere.md`
- `docs/qa-testing-guide.md`
