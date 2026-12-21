# Panduan Deployment — PythonAnywhere

Panduan singkat menjalankan WEB-BKMM di [PythonAnywhere](https://www.pythonanywhere.com/)
dengan konfigurasi production yang sudah tersedia di `config/settings.py`.

## Konfigurasi yang sudah disiapkan di kode

| Kebutuhan | Penanganan di `config/settings.py` |
|---|---|
| `DEBUG=False` | Default **False**. Dev lokal mengaktifkan `DJANGO_DEBUG=True` di file `.env` |
| `ALLOWED_HOSTS` berisi domain | Dibaca dari `DJANGO_ALLOWED_HOSTS` (default sudah memuat placeholder `.pythonanywhere.com`) |
| `SECRET_KEY` rahasia production | Wajib `DJANGO_SECRET_KEY`; tanpa itu + `DEBUG=False` aplikasi **menolak start** |
| Static via `STATIC_ROOT` | `STATIC_ROOT = staticfiles/` + WhiteNoise (`whitenoise.middleware.WhiteNoiseMiddleware`, `CompressedManifestStaticFilesStorage`) |
| SQLite di penyimpanan persisten | Default `db.sqlite3` di root repo (home directory); bisa diganti `DJANGO_DB_PATH` — **jangan** taruh di `/tmp` |

## Langkah 1 — Buat web app

1. Login PythonAnywhere → **New App** → pilih versi Python yang dipakai proyek (3.12).
2. Di tab **Files**, buat clone repo (atau unggah zip):
   ```bash
   cd ~
   git clone https://github.com/kimithora/web-bkmm.git
   cd web-bkmm
   ```

## Langkah 2 — Virtual environment & dependency

```bash
cd ~/web-bkmm
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Langkah 3 — Konfigurasi environment (`.env`)

Buat file `.env` di root repo (atau set env var di WSGI config):

```bash
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=<hasil: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())">
DJANGO_ALLOWED_HOSTS=<username>.pythonanywhere.com
DJANGO_DB_PATH=/home/<username>/web-bkmm/db.sqlite3
```

> `DJANGO_DB_PATH` menunjuk ke **home directory** (persisten). Jangan pernah menaruh
> `db.sqlite3` di `/tmp` — direktori itu dibersihkan dan datanya hilang.

Untuk mengirim email OTP sungguhan, tambahkan juga variabel `DJANGO_EMAIL_*`
(lihat `.env.example`).

## Langkah 4 — Migrasi database

```bash
cd ~/web-bkmm
.venv/bin/python manage.py migrate
.venv/bin/python manage.py collectstatic --noinput
```

`collectstatic` mengisi `staticfiles/` (sudah di-gitignore) — wajib sebelum web app jalan.

### Media upload (`/media/`) — wajib agar gambar tidak 404

File yang diunggah pengguna (gambar layanan/inventaris, sampul/foto galeri, bukti
pembayaran, file laporan) disimpan ke `MEDIA_ROOT` = `/home/<username>/web-bkmm/media`
dan **tidak ikut git** (folder `media/` ada di `.gitignore`).

WhiteNoise hanya menyajikan file statis (`staticfiles/`), bukan media. Saat
`DEBUG=False`, Django tidak lagi otomatis melayani `/media/`. Karena itu lakukan
salah satu (disarankan keduanya):

1. **Mapping Static files di dashboard PythonAnywhere** (disarankan, paling cepat):
   - Buka tab **Web** → bagian **Static files** → **Add a new static file mapping**
   - **URL**: `/media/`
   - **Directory**: `/home/<username>/web-bkmm/media`
   - Klik **Reload** web app.

2. **Fallback di kode (sudah disiapkan di `config/urls.py`)**: ketika
   `DEBUG=False`, rute `re_path(r'^media/...')` memakai `django.views.static.serve`
   sehingga `/media/` tetap dilayani walau mapping dashboard belum dibuat. Mapping
   dashboard tetap lebih disarankan untuk performa.

Untuk mengisi gambar contoh katalog inventaris di server, jalankan:

```bash
cd ~/web-bkmm
.venv/bin/python manage.py seed_inventory_catalog
```

Cek cepat: buka `https://<username>.pythonanywhere.com/media/<path-file-yang-ada>`
→ harus tampil gambarnya, bukan `404 Not Found`. Jika masih 404, pastikan file
benar-benar ada di `/home/<username>/web-bkmm/media/...` dan web app sudah di-reload.

## Langkah 5 — WSGI config

Di tab **Web**, set:

- **Source code**: `/home/<username>/web-bkmm`
- **Working directory**: `/home/<username>/web-bkmm`
- Edit file WSGI (biasanya `/var/www/<username>_pythonanywhere_com_wsgi.py`):

```python
import os
import sys

home = '/home/<username>'
project = os.path.join(home, 'web-bkmm')

sys.path.insert(0, project)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
# Pastikan .env terbaca: settings.py membaca BASE_DIR/'.env'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Reload web app setelah perubahan.

## Langkah 6 — Verifikasi

- Buka `https://<username>.pythonanywhere.com/` → halaman beranda tampil.
- `https://<username>.pythonanywhere.com/admin/` → Django admin.
- Cek log error di tab **Web → Error log** bila ada masalah.

## Catatan

- **Plan gratis** PythonAnywhere hanya HTTP (`http://`) — karena itu
  `SECURE_SSL_REDIRECT`, HSTS, dan cookie secure default **mati** dan bisa diaktifkan
  lewat env (`DJANGO_SECURE_SSL_REDIRECT=True`, `DJANGO_SESSION_COOKIE_SECURE=True`,
  `DJANGO_CSRF_COOKIE_SECURE=True`, `DJANGO_SECURE_HSTS_SECONDS=31536000`)
  begitu situs berada di belakang HTTPS.
- REST API tetap tersedia di `/api/...` dengan `TokenAuthentication`.
- Perubahan kode: `git pull` lalu reload web app (WSGI) di dashboard PythonAnywhere.
