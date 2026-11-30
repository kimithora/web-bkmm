# web-bkmm

## Menjalankan proyek

Jalankan perintah berikut di PowerShell dari folder proyek.

### Persiapan pertama kali

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install django
python manage.py migrate
```

### Menjalankan server

Aktifkan virtual environment jika belum aktif, lalu jalankan:

```powershell
python manage.py runserver 8100
```

Buka [http://127.0.0.1:8100/](http://127.0.0.1:8100/) di browser.