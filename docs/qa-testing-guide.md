# Panduan Testing QA — WEB-BKMM / LAREH (Backend Tahap 2)

**Penanggung jawab:** Yana — System Analyst & QA Engineer
**Cakupan:** Backend Django REST API (auth, 4 role, dan 9 aplikasi) per 8 Desember 2026
**Tujuan:** daftar periksa (checklist) pengujian manual + acuan test otomatis yang sudah ada, agar hasil uji terdokumentasi dan bisa diulang (reproducible) oleh siapa pun di tim.

---

## 1. Kondisi & Persiapan Pengujian

### 1.1 Status migrasi (sudah selesai)

Migrasi awal **sudah dibuat dan dijalankan** untuk 9 aplikasi (`0001_initial` berstatus `[X]`) dan database lokal `backend/db.sqlite3` sudah terisi. Untuk mesin baru/clone baru, ulangi:

```powershell
# dari root repo
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
cd backend
python manage.py migrate
python manage.py seed_demo_users   # akun demo development (opsional)
python manage.py runserver 8100
```

Verifikasi migrasi setiap saat (semua harus `[X]`):

```powershell
python manage.py showmigrations accounts services packages bookings schedules inventory payments galleries reports
```

### 1.2 Akun uji (hasil `seed_demo_users`, khusus development)

| Username | Password | Role | Catatan |
|---|---|---|---|
| `superadmin` | `SuperAdmin123!` | `superadmin` | Semua akses, bisa membuat akun staf |
| `adminbkmm` | `AdminBKMM123!` | `admin_bkmm` | Staf BKMM (Django admin `is_staff`) |
| `clientdemo` | `Client12345!` | `client` | Pengguna layanan umum |
| `picdemo` | `PicKampus123!` | `pic_kampus` | PIC kampus (profil: Universitas Padjadjaran) |

### 1.3 Alat uji yang disarankan

- **Browser** — Browsable API DRF (`http://127.0.0.1:8100/api/...`) dan Django admin (`/admin/`, login sebagai `superadmin`/`adminbkmm`).
- **Postman / Insomnia** (atau PowerShell `Invoke-RestMethod`) — untuk request dengan header `Authorization: Token <token>`.
- **Token diingat per sesi:** setelah login, simpan `token` dari respons. Logout/ganti password membuat token lama tidak berlaku — ini bagian dari skenario uji.

### 1.4 Urutan pembuatan data uji (disarankan)

1. Login sebagai `superadmin`/`adminbkmm`.
2. Buat `ServiceCategory` → `Service`, dan/atau `ServicePackage` beserta `items`-nya.
3. (Opsional) Buat grup seniman + anggota, kategori & barang inventaris.
4. Login sebagai `clientdemo`/`picdemo` → buat `Booking` dari layanan/paket.
5. Buat `Payment` untuk booking tersebut → verifikasi sebagai staf.
6. Buat jadwal untuk booking, album galeri, dan laporan (cek masing-masing).

---

## 2. Test Otomatis yang Sudah Ada (29 test, harus selalu lolos)

Jalankan dari folder `backend` (penting: discovery test bekerja dari sini):

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py test -v 2
# Hasil diharapkan: Ran 29 tests ... OK
```

| File | Isi pengujian |
|---|---|
| `backend/accounts/tests.py` | Sinkronisasi flag role (`is_staff`/`is_superuser`), register client, PIC tanpa kampus ditolak, register sebagai admin ditolak, login via email + `/me`, logout menghapus token, superadmin membuat admin BKMM, admin BKMM tidak bisa membuat user & tidak melihat superadmin, client ditolak dari `/users/`, ganti password |
| `backend/accounts/test_otp.py` | Registrasi OTP: akun nonaktif + digest tersimpan (bukan plaintext), login sebelum verifikasi ditolak, salah→benar→replay ditolak, kunci setelah 5× salah, kedaluwarsa, cooldown resend 60 detik. Reset password: anti-enumeration, token reset sekali pakai, token login lama dicabut, audit log tercatat |
| `backend/bookings/tests.py` | Client membuat booking (kode `BK-…` & total otomatis), booking orang lain tidak terlihat, admin mengubah status + riwayat, transisi tidak sah ditolak, client tidak bisa mengubah status, item booking harus tepat satu sumber |
| `backend/payments/tests.py` | Client membuat pembayaran `pending`, client tidak bisa verifikasi, admin memverifikasi, verifikasi ganda ditolak |
| `backend/services/tests.py` | Publik hanya melihat layanan aktif, client tidak bisa menulis katalog |

**Cakupan yang belum ada test otomatisnya** (prioritas uji manual, lalu usulkan penambahan test ke pengembang): `packages`, `schedules`, `inventory`, `galleries`, `reports`, serta upload gambar/file.

### Entry criteria (mulai uji hanya bila)

- [ ] `manage.py check` → *no issues*
- [ ] `showmigrations` semua `[X]`
- [ ] `seed_demo_users` berhasil (4 akun)
- [ ] Test otomatis 29/29 lolos pada commit yang diuji (catat hash commit di laporan)

### Exit criteria (fitur dinyatakan selesai uji bila minimal)

- [ ] Semua kasus **P1** (auth, role/RBAC, booking, pembayaran) berstatus *Pass*, atau bugnya sudah tercatat & diterima tim
- [ ] Tidak ada bug *Critical/High* terbuka
- [ ] Test otomatis tetap 29/29 lolos (tidak ada regresi)
- [ ] Catatan hasil uji diisi di §7 (atau issue/laporan terpisah yang tertaut)

---

## 3. Matriks Akses Role (RBAC) — acuan utama pengujian izin

`✔` = boleh, `—` = ditolak (401/403), `milik sendiri` = hanya data milik user yang login.

| Sumber daya / aksi | Publik (tanpa login) | `client` | `pic_kampus` | `admin_bkmm` | `superadmin` |
|---|---|---|---|---|---|
| Baca katalog aktif (services, packages, inventory, galeri terbit) | ✔ | ✔ | ✔ | ✔ | ✔ |
| Tulis katalog (services, packages, inventory, galeri) | — | — | — | ✔ | ✔ |
| Register akun | ✔ (role client/PIC saja) | — | — | — | — |
| Booking: buat & lihat | — | milik sendiri | milik sendiri | semua | semua |
| Booking: ubah status | — | — | — | ✔ | ✔ |
| Pembayaran: buat | — | booking miliknya | booking miliknya | semua | semua |
| Pembayaran: verify/reject | — | — | — | ✔ | ✔ |
| Jadwal: baca | — | terkait bookingnya | terkait bookingnya | semua | semua |
| Jadwal & grup: tulis | — | — | — | ✔ | ✔ |
| Laporan (reports) | — | — | — | ✔ | ✔ |
| Manajemen user (`/api/auth/users/`) | — | — | — | hanya client/PIC | semua, termasuk buat staf |
| Buat akun staf | — | — | — | — | ✔ saja |

---

## 4. Kasus Uji Manual (Functional)

Format: **ID — skenario → langkah ringkas → hasil diharapkan**. Prioritas: **P1** = kritis, **P2** = penting, **P3** = pelengkap.

### 4.1 Autentikasi & registrasi — `/api/auth/`

| ID | Pri | Skenario & langkah | Hasil diharapkan |
|---|---|---|---|
| TC-AUTH-01 | P1 | Register sebagai client (POST `/register/`, isi lengkap) | 201; profil terisi (phone dsb.); akun **nonaktif** dan email OTP terkirim; belum bisa login |
| TC-AUTH-02 | P1 | Register sebagai `pic_kampus` **tanpa** `campus_name` | 400 dengan pesan wajib nama kampus; akun tidak tercipta |
| TC-AUTH-03 | P1 | Register dengan `"role": "admin_bkmm"` / `"superadmin"` | 400; tidak ada jalur publik menjadi staf |
| TC-AUTH-04 | P1 | Register dengan email yang sudah dipakai (termasuk beda kapital) | 400 pesan email sudah digunakan |
| TC-AUTH-05 | P1 | Register password lemah (umum/pendek/numerik/sama username) | 400 dari validator password Django |
| TC-AUTH-06 | P1 | Login dengan **username**, lalu ulangi dengan **email** | Keduanya 200 dan mengembalikan `token` + data user ber-role benar |
| TC-AUTH-07 | P1 | Login password salah / user tidak ada | 401, pesan generik (tidak membocorkan info akun) |
| TC-AUTH-08 | P2 | Login akun nonaktif (`is_active=false` via admin) | 403 "Akun tidak aktif" |
| TC-AUTH-09 | P1 | `GET /me/` dengan token; tanpa token | Dengan token 200; tanpa token 401 |
| TC-AUTH-10 | P1 | `PATCH /me/` ubah nama/telepon; coba selipkan `"role": "admin_bkmm"` | Perubahan profil tersimpan; **role tidak berubah** |
| TC-AUTH-11 | P1 | `POST /logout/` lalu pakai token lama ke `/me/` | 204; token lama → 401 |
| TC-AUTH-12 | P1 | Ganti password (benar) → login token lama & password lama | Token lama 401; password lama gagal login; password baru berhasil |
| TC-AUTH-13 | P2 | Ganti password dengan password saat ini salah / password baru = lama | 400, password tidak berubah |
| TC-AUTH-14 | P2 | Profil PIC: kosongkan `campus_name` lewat `PATCH /me/` | 400 wajib nama kampus |
| TC-OTP-01 | P1 | Verifikasi registrasi dengan OTP benar (dari email) | 200; akun aktif dan bisa login; OTP tidak bisa dipakai ulang (replay → 400) |
| TC-OTP-02 | P1 | Verifikasi dengan OTP salah 5×, lalu OTP yang benar | Percobaan ke-5 mengunci OTP; kode benar sesudahnya tetap 400 |
| TC-OTP-03 | P1 | Verifikasi setelah OTP kedaluwarsa (>5 menit / atur `expires_at` di DB) | 400 generik |
| TC-OTP-04 | P1 | Kirim ulang OTP registrasi dalam 60 detik; lalu setelah cooldown | Pertama 429; setelah cooldown 200 dan OTP lama tidak berlaku, OTP baru berlaku |
| TC-OTP-05 | P1 | Cek tabel `EmailOTPChallenge` di Django admin/DB | Hanya digest 64 karakter yang tersimpan; kode asli tidak ada di DB/log |
| TC-OTP-06 | P1 | Lupa password untuk email **tidak terdaftar** | 200 dengan pesan generik yang sama seperti email terdaftar; tidak ada email keluar |
| TC-OTP-07 | P1 | Alur penuh lupa password: forgot → verify OTP → confirm password baru | Token reset sekali pakai; sesudah reset semua token login lama dicabut; password lama gagal login, yang baru berhasil |
| TC-OTP-08 | P1 | Confirm reset dengan password lemah, lalu ulangi dengan password kuat (token sama) | Lemah → 400 dan token belum hangus; kuat → 200 |
| TC-OTP-09 | P2 | Replay `reset_token` setelah berhasil dipakai; token kedaluwarsa (>10 menit) | 400 untuk keduanya |
| TC-OTP-10 | P2 | Cek Django admin → Security audit log | Kejadian OTP diminta/gagal/berhasil & reset tercatat dengan IP dan waktu |

### 4.2 Manajemen user (staf) — `/api/auth/users/`

| ID | Pri | Skenario & langkah | Hasil diharapkan |
|---|---|---|---|
| TC-USER-01 | P1 | Sebagai superadmin: buat user role `admin_bkmm` | 201; user baru `is_staff=true`; bisa login Django admin |
| TC-USER-02 | P1 | Sebagai admin BKMM: coba buat user (POST) | 403 |
| TC-USER-03 | P1 | Sebagai admin BKMM: `GET /users/` | Hanya client & PIC yang tampil; superadmin/admin lain tidak terlihat |
| TC-USER-04 | P1 | Sebagai admin BKMM: GET/PATCH akun superadmin (tebak ID) | 404 (di luar queryset-nya) |
| TC-USER-05 | P2 | Sebagai superadmin: ubah role client → `pic_kampus` tanpa kampus | 400; flag staff/superuser ikut berubah sesuai role baru bila valid |
| TC-USER-06 | P2 | Pengguna mengubah role **akunnya sendiri** via endpoint ini | 400 (tidak bisa mengubah role sendiri) |
| TC-USER-07 | P2 | Hapus akun sendiri | 400; akun tidak terhapus |
| TC-USER-08 | P2 | Filter `?role=pic_kampus` dan `?search=<nama/email>` | Hasil terfilter benar |
| TC-USER-09 | P3 | Client/PIC mengakses `/users/` | 403 |

### 4.3 Katalog — services, packages, inventory, galleries

| ID | Pri | Skenario & langkah | Hasil diharapkan |
|---|---|---|---|
| TC-CAT-01 | P1 | Tanpa login: `GET /api/services/` & `/api/packages/` | 200; hanya item `is_active=true` yang tampil |
| TC-CAT-02 | P1 | Sebagai client: POST layanan baru | 403 |
| TC-CAT-03 | P1 | Sebagai admin: buat kategori (slug terisi otomatis) → buat layanan aktif & nonaktif | 201; publik hanya melihat yang aktif, admin melihat semua |
| TC-CAT-04 | P2 | Sebagai admin: buat paket dengan 2 items; baca kembali | Items tersimpan; ubah items lewat PATCH mengganti daftar items |
| TC-CAT-05 | P2 | Paket dengan service yang sama dua kali | 400/409 (constraint unik paket+layanan) |
| TC-CAT-06 | P2 | Harga negatif pada layanan/paket/barang | 400 validasi `>= 0` |
| TC-CAT-07 | P2 | Cari `?search=` dan urutkan `?ordering=price` pada layanan | Hasil pencarian/pengurutan benar; pagination tampil (20/halaman) |
| TC-CAT-08 | P2 | Inventaris: barang `is_active=false` tidak muncul untuk publik | Sesuai harapan; admin tetap melihatnya |
| TC-CAT-09 | P2 | Galeri: album belum terbit (`is_published=false`) | Tidak tampil untuk publik/client; tampil untuk admin |
| TC-CAT-10 | P3 | Upload file bukan gambar ke field `image` layanan/galeri/pembayaran | 400 validasi gambar (Pillow); file gambar valid diterima & terunggah ke `media/` |

### 4.4 Booking — `/api/bookings/`

| ID | Pri | Skenario & langkah | Hasil diharapkan |
|---|---|---|---|
| TC-BKG-01 | P1 | Client membuat booking 1 layanan × 2 | 201; `booking_code` terisi (`BK-…`), status `pending`, `item_name` & `unit_price` terisi otomatis dari layanan, `total_price` = 2 × harga |
| TC-BKG-02 | P1 | Client membuat booking berisi **paket** | Sama seperti TC-BKG-01 memakai harga paket |
| TC-BKG-03 | P1 | Item tanpa service/package, atau keduanya sekaligus; `quantity` 0 | 400 untuk ketiganya |
| TC-BKG-04 | P1 | Client lain (atau PIC lain) membuka/me-GET booking milik client pertama | 404/tidak muncul di daftar (scoping milik sendiri) |
| TC-BKG-05 | P1 | Admin: `POST /{id}/change-status/` pending→confirmed (dengan catatan) | 200; status berubah; muncul di `GET /{id}/status-history/` dengan `changed_by` admin & catatan |
| TC-BKG-06 | P1 | Transisi tidak sah: pending→completed, completed→confirmed, cancelled→confirmed | 400 pesan transisi tidak sah |
| TC-BKG-07 | P1 | Client mencoba change-status bookingnya sendiri | 403 |
| TC-BKG-08 | P2 | `event_end_at` ≤ `event_start_at` | 400 |
| TC-BKG-09 | P2 | Admin membuat booking untuk client (isi `customer`); admin membuat tanpa `customer` | Dengan customer: 201. Tanpa customer: 400 wajib pemesan |
| TC-BKG-10 | P2 | Admin memilihkan pemesan ber-role `admin_bkmm` | 400 (pemesan harus client/PIC) |
| TC-BKG-11 | P2 | PATCH booking oleh pemilik (ubah tanggal/lokasi/items) | Tersimpan; `total_price` terhitung ulang dari items; status tidak bisa diubah lewat PATCH |
| TC-BKG-12 | P3 | Filter `?status=pending` sebagai admin | Hanya booking berstatus itu yang tampil |

> **Catatan untuk diuji & dikonfirmasi (keputusan bisnis):** saat ini pemilik booking dapat melakukan PATCH dan DELETE pada bookingnya sendiri (termasuk yang sudah `confirmed`). Pastikan ini memang yang diinginkan — bila tidak, catat sebagai temuan untuk pengembang (lihat §6).

### 4.5 Pembayaran — `/api/payments/`

| ID | Pri | Skenario & langkah | Hasil diharapkan |
|---|---|---|---|
| TC-PAY-01 | P1 | Client membuat pembayaran untuk bookingnya (DP, transfer, upload bukti) | 201; status `pending`, `payment_code` terisi (`PAY-…`), `verified_by/at` kosong |
| TC-PAY-02 | P1 | Client membayar booking **milik orang lain** | 400 (validasi kepemilikan booking) |
| TC-PAY-03 | P1 | Admin `POST /verify/` | 200 `verified`; `verified_by` = admin; `verified_at` terisi |
| TC-PAY-04 | P1 | Admin `POST /reject/` untuk pembayaran pending lain | 200 `rejected` dengan verified_by/at terisi |
| TC-PAY-05 | P1 | Verify/reject yang sudah diproses; client mencoba verify | Sudah diproses → 400; client → 403 |
| TC-PAY-06 | P2 | Pembayaran baru dengan payload berisi `"status": "verified"` | Status tetap `pending` (field read-only) |
| TC-PAY-07 | P2 | Nominal negatif; `amount` melebihi total booking | Negatif → 400. Melebihi total → **saat ini diterima** (catat sebagai observasi, §6) |
| TC-PAY-08 | P3 | Filter `?booking=<id>` dan `?status=pending` | Hasil terfilter benar |

### 4.6 Jadwal, grup & inventaris reservasi

| ID | Pri | Skenario & langkah | Hasil diharapkan |
|---|---|---|---|
| TC-SCH-01 | P1 | Admin membuat grup + anggota (peran penari/pemusik/pimpinan) | 201; `member_count` bertambah; anggota duplikat (grup+user sama) → 400 |
| TC-SCH-02 | P1 | Admin membuat jadwal terikat booking; client pemilik booking membaca jadwal | Client pemilik melihatnya; client lain tidak |
| TC-SCH-03 | P2 | Jadwal `end_at` ≤ `start_at` | 400 |
| TC-SCH-04 | P2 | Client mencoba membuat jadwal/grup | 403 (tulis khusus staf); baca grup bersifat publik untuk yang aktif |
| TC-INV-01 | P1 | Client membuat reservasi untuk bookingnya (harga/hari terisi otomatis dari barang) | 201, status awal `reserved` |
| TC-INV-02 | P2 | Reservasi tanggal selesai < mulai; jumlah 0; reservasi untuk booking orang lain | 400 untuk ketiganya |
| TC-INV-03 | P3 | **Observasi:** reservasi melebihi `stock_total` atau tanggal tumpang-tindih dengan reservasi lain | Saat ini diterima API — catat sebagai gap §6, bukan lolos/gagal diam-diam |

### 4.7 Laporan & Django admin

| ID | Pri | Skenario & langkah | Hasil diharapkan |
|---|---|---|---|
| TC-RPT-01 | P1 | Client/PIC mengakses `GET /api/reports/` | 403 |
| TC-RPT-02 | P1 | Admin membuat laporan (jenis, periode, ringkasan, file) | 201; `generated_by` = admin yang login |
| TC-RPT-03 | P2 | Periode selesai < mulai | 400 |
| TC-ADM-01 | P1 | Login `/admin/` sebagai superadmin & admin BKMM; client/PIC mencoba | Staf masuk & melihat menu sesuai model yang didaftarkan; client/PIC ditolak |
| TC-ADM-02 | P2 | Ubah role user dari Django admin | Flag `is_staff`/`is_superuser` tersinkron mengikuti role setelah simpan |

### 4.8 Non-fungsional & keamanan dasar (smoke)

| ID | Pri | Skenario & langkah | Hasil diharapkan |
|---|---|---|---|
| TC-NFR-01 | P1 | Semua endpoint tulis tanpa token | 401 |
| TC-NFR-02 | P1 | Token palsu/rusak pada endpoint terproteksi | 401 |
| TC-NFR-03 | P2 | Respons error tidak menampilkan traceback/stack trace ke pengguna | JSON pesan validasi yang rapi |
| TC-NFR-04 | P2 | CORS: request dari origin `http://localhost:5500` (frontend Live Server) | Header CORS ada; origin tidak terdaftar ditolak browser |
| TC-NFR-05 | P2 | Daftar 25+ data pada endpoint list | Terpaginasi 20/halaman dengan `count/next/previous` |
| TC-NFR-06 | P3 | Waktu respons list/detail umum terasa instan di data kecil (± puluhan baris) | Tidak ada timeout/hang; tidak ada error 500 di console server |

---

## 5. Tugas System Analyst (selain menjalankan kasus uji)

1. **Traceability ERD ↔ implementasi.** Cocokkan `ERD.mmd` dengan model aktual dan catat penyesuaian yang disengaja:
   - `USER_PROFILES` berlaku untuk **semua** role (bukan hanya customer); PIC kampus punya field `campus_name` wajib.
   - Peran user kini 4: `superadmin`, `admin_bkmm`, `client`, `pic_kampus` (ERD lama: customer/admin).
   - Penambahan kecil yang masuk akal: `title` pada album galeri, `period_start` pada laporan, `name` pada kategori inventaris.
2. **Perbarui dokumen kebutuhan (SRS/use case)** dengan aktor & hak akses pada matriks §3; pastikan use case "mengelola user" dibatasi seperti implementasi (buat staf = superadmin saja).
3. **Validasi aturan bisnis** bersama tim pada daftar §6; hasil keputusan dicatat (diterima sebagai batasan tahap ini / dijadwalkan / bug).
4. **Jaga konsistensi dokumentasi:** README (status, endpoint auth, cara migrasi), `docs/changelog.md` untuk tiap rilis/perubahan, dan panduan ini bila endpoint berubah.

## 6. Gap & Pertanyaan Terbuka untuk Dikonfirmasi ke Tim

Hal-hal berikut **memang belum/baru disengaja dibatasi** pada tahap ini — uji sebagai "observasi", jangan langsung vonis bug sebelum keputusan tim:

| # | Topik | Kondisi sekarang | Pertanyaan keputusan |
|---|---|---|---|
| G-1 | Reset password via email | **Sudah diimplementasikan** lewat OTP (lihat TC-OTP-06 s.d. 10); email development memakai console backend | Siapkan SMTP production (`DJANGO_EMAIL_*`) sebelum rilis |
| G-2 | Login sosial (Google OAuth, disebut di README awal) | Belum diimplementasikan | Tetap direncanakan atau ditunda? |
| G-3 | Token tidak kedaluwarsa | Token DRF berlaku sampai logout/ganti password | Dapat diterima untuk tugas ini? |
| G-4 | Edit/hapus booking oleh pemilik | Pemilik bisa PATCH/DELETE bookingnya, termasuk yang sudah confirmed | Diizinkan atau perlu dibatasi per status? |
| G-5 | Validasi stok & jadwal bentrok | Reservasi tidak memeriksa `stock_total`/tumpang-tindih tanggal; jadwal tidak memeriksa grup yang sama di jam bersamaan | Perlu validasi konflik sebelum demo? |
| G-6 | Nominal pembayaran | Tidak divalidasi terhadap total booking (bisa melebihi) | Perlu aturan DP minimal/pelunasan pas? |
| G-7 | Status pembayaran `expired` | Ada di pilihan status, belum ada mekanisme kedaluwarsa otomatis | Biarkan manual dulu? |
| G-8 | Laporan | Baru arsip CRUD (judul/jenis/periode/file/ringkasan); belum ada pembuatan/export otomatis | Cukup untuk tahap ini? |
| G-9 | Notifikasi | Tidak ada email/notifikasi perubahan status booking/pembayaran | Di luar scope tahap ini? |

## 7. Pencatatan Hasil & Pelaporan Bug

### 7.1 Log eksekusi (isi per sesi uji)

| Tanggal | Commit/Branch | Tester | ID kasus | Hasil (Pass/Fail/Blocked) | Bukti (screenshot/respons) | Bug # |
|---|---|---|---|---|---|---|
| | | | | | | |

### 7.2 Template laporan bug (GitHub Issue)

```
Judul: [QA][<area>] <ringkasan singkat>   (contoh: [QA][auth] Register PIC tanpa kampus berhasil)
Severity: Critical / High / Medium / Low
Lingkungan: branch/commit …, browser/Postman, OS, tanggal
Akun/role yang dipakai: …
Langkah reproduksi:
  1. …
  2. …
Hasil diharapkan: …
Hasil aktual: …
Bukti: screenshot / respons JSON (status code + body) / log server
ID kasus terkait: TC-…
```

**Severity:** *Critical* = sistem tidak bisa dipakai / eskalasi privilege (mis. publik bisa jadi admin); *High* = fitur P1 salah (booking/pembayaran/status); *Medium* = validasi hilang, data tidak konsisten; *Low* = tampilan/pesan.

### 7.3 Checklist regresi ringkas (setiap ada perubahan backend)

- [ ] `manage.py check` bersih + `showmigrations` semua `[X]` (migrasi baru diterapkan bila ada)
- [ ] 29 test otomatis lolos (`cd backend` → `python manage.py test`)
- [ ] Ulangi kasus P1 pada §4.1–4.5 (auth, RBAC user, booking, pembayaran)
- [ ] Smoke endpoint utama tanpa token (401) dan dengan token tiap role

---

*Dokumen ini hidup: perbarui bila endpoint, role, atau aturan bisnis berubah, dan catat perubahannya di `docs/changelog.md`.*
