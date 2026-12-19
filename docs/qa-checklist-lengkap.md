# Checklist Kerja QA Lengkap — WEB-BKMM / LAREH

**Peran:** QA (Yana — System Analyst & QA Engineer)
**Cakupan:** Backend Django REST API (9 aplikasi + auth) dan frontend statis `frontend/index.html`
**Pasangan dokumen:** `docs/qa-testing-guide.md` (kasus uji TC-* detail per endpoint) — dokumen ini adalah *daftar kerja harian* QA: point apa yang dicek, dan cara ngeceknya.

> **Legenda cara cek**
> - `[Manual]` — dikerjakan manusia lewat browser / Postman / Django admin: klik, isi form, kirim request, bandingkan respons.
> - `[Coding]` — dikerjakan lewat perintah terminal / test otomatis / baca kode. QA **tidak wajib memperbaiki kode**; QA menjalankan, membaca hasil, dan melaporkan. Perbaikan oleh developer yang bertanggung jawab (backend: Kimi, frontend: Oliv).
> - `[Hybrid]` — manual untuk menemukan, coding untuk membuktikan/mengulang (mis. bug manual lalu dibuatkan test otomatis).

---

## 1. Persiapan Sebelum Testing (Entry Criteria)

- [ ] `[Coding]` Ambil kode terbaru: `git switch develop` → `git pull origin develop`, catat commit: `git log --oneline -1`
- [ ] `[Coding]` Aktifkan venv & install dependency dari root repo:
  `.\.venv\Scripts\Activate.ps1` lalu `python -m pip install -r backend\requirements.txt`
- [ ] `[Coding]` `cd backend` → `python manage.py check` → harus *no issues*
- [ ] `[Coding]` `python manage.py showmigrations accounts services packages bookings schedules inventory payments galleries reports` → semua `[X]`
- [ ] `[Coding]` Bila belum ada migrasi baru yang tertunda: `python manage.py makemigrations --check --dry-run` → tidak boleh ada perubahan model yang belum dibuat migrasinya
- [ ] `[Manual]` Jalankan server: `python manage.py runserver 8100`, buka `http://127.0.0.1:8100/api/` dan `/admin/` — tidak error
- [ ] `[Hybrid]` Siapkan 4 akun demo (`python manage.py seed_demo_users` bila belum ada): `superadmin`, `adminbkmm`, `clientdemo`, `picdemo` — password ada di `docs/qa-testing-guide.md` §1.2
- [ ] `[Manual]` Siapkan Postman/Insomnia + collection per role (token disimpan per role di environment Postman — jangan tertukar antar-role)

**Sinyal berhenti:** kalau `check`/migrasi/test dasar gagal, catat sebagai bug *blocker*, jangan lanjut testing fitur di atas fondasi yang rusak.

## 2. Smoke Test (10 Menit, Setiap Ada Perubahan)

- [ ] `[Coding]` Test otomatis semua lolos: `python manage.py test -v 2` (dari folder `backend`) → hasil akhir `OK`
- [ ] `[Manual]` Tanpa token, hitung endpoint tulis (POST/PATCH/DELETE) → semua `401`
- [ ] `[Manual]` Login 4 role (username **dan** email) → token + role benar
- [ ] `[Manual]` Admin buat 1 layanan aktif → publik bisa melihat, client tidak bisa POST (`403`)
- [ ] `[Manual]` Client buat 1 booking → kode `BK-…`, total terhitung, status `pending`
- [ ] `[Manual]` Client buat pembayaran → status `pending`; admin verify → `verified`
- [ ] `[Manual]` Buka `frontend/index.html` via `python -m http.server 5500 --directory frontend` → halaman tampil, tidak ada error merah di Console browser

## 3. Autentikasi & OTP — `/api/auth/`

*Detail kasus: TC-AUTH-01…14, TC-OTP-01…10 di guide.*

- [ ] `[Manual]` Register `client` lengkap → `201`, akun **nonaktif**, OTP terkirim, belum bisa login
- [ ] `[Manual]` Register `pic_kampus` **tanpa** `campus_name` → `400`
- [ ] `[Manual]` Register dengan `"role": "admin_bkmm"/"superadmin"` → `400` (tidak ada jalur publik jadi staf) — *bug Critical bila lolos*
- [ ] `[Manual]` Register email duplikat (termasuk beda kapital) & password lemah/pendek/numerik → `400`
- [ ] `[Manual]` Verifikasi OTP benar → akun aktif bisa login; OTP yang sama dipakai lagi → `400`
- [ ] `[Manual]` OTP salah 5× → terkunci, kode benar sesudahnya tetap `400`; OTP kedaluwarsa (>5 menit) → `400`
- [ ] `[Manual]` Resend OTP <60 detik → `429`; sesudah cooldown → OTP lama mati, OTP baru jalan
- [ ] `[Coding]` Cek DB/Django admin tabel OTP: hanya digest HMAC (64 char hex), **kode asli tidak boleh ada di DB/log** — cari juga di terminal: OTP hanya muncul di email/console dev
- [ ] `[Manual]` Forgot-password email **tidak terdaftar** → respons generik sama seperti email terdaftar (anti-enumeration), tidak ada email keluar
- [ ] `[Manual]` Alur reset penuh: forgot → verify OTP → confirm password baru → semua token lama dicabut, password lama gagal login, yang baru berhasil; `reset_token` dipakai ulang → `400`
- [ ] `[Manual]` Confirm reset dengan password lemah → `400` **dan token belum hangus** (masih bisa diulang dengan password kuat)
- [ ] `[Manual]` Logout → token lama ke `/me/` = `401`; ganti password benar → token lama `401`; ganti dengan password lama salah → `400`
- [ ] `[Manual]` `PATCH /me/` selipkan `"role": "admin_bkmm"` → role **tidak berubah**; PIC kosongkan `campus_name` → `400`
- [ ] `[Hybrid]` Cek Django admin → Security Audit Log mencatat kejadian OTP/reset (waktu, IP, hasil)

## 4. Matriks Role / RBAC (4 Role × Semua Endpoint)

*Acuan: tabel matriks di guide §3. Cara: login sebagai role yang diuji, coba aksi, bandingkan status code.*

- [ ] `[Manual]` Publik: hanya baca katalog **aktif** (services, packages, inventory, galeri terbit); semua tulis → `401`
- [ ] `[Manual]` `client`/`pic_kampus`: tulis katalog, ubah status booking, verify pembayaran, tulis jadwal/grup, akses reports, akses `/users/` → `403`
- [ ] `[Manual]` Client A tidak bisa melihat/mengubah booking, pembayaran, jadwal milik client B (tebak/ubah ID di URL) → `404` / tidak muncul di list
- [ ] `[Manual]` `admin_bkmm`: kelola katalog, ubah status booking, verify/reject pembayaran, jadwal/grup, reports; di `/users/` hanya melihat `client`/`pic_kampus`
- [ ] `[Manual]` `superadmin`: semua akses admin_bkmm **plus** membuat akun staf; hanya superadmin yang bisa POST user staf
- [ ] `[Manual]` Tiap role coba **token palsu/rusak/kosong** pada endpoint terproteksi → `401`
- [ ] `[Coding]` Baca `permissions.py` tiap aplikasi — pastikan tidak ada viewset baru tanpa permission class yang jelas; grep: `rg "permission_classes" backend --glob "!**/__pycache__/**"`

## 5. Manajemen User oleh Staf — `/api/auth/users/`

- [ ] `[Manual]` Superadmin buat user `admin_bkmm` → `201`, `is_staff=true`, bisa login `/admin/`
- [ ] `[Manual]` Admin BKMM coba buat user → `403`; admin BKMM GET/PATCH akun superadmin (tebak ID) → `404`
- [ ] `[Manual]` Ubah role client → `pic_kampus` tanpa kampus → `400`; ubah role valid → flag `is_staff/is_superuser` ikut berubah
- [ ] `[Manual]` User mengubah role/hapus **akunnya sendiri** → `400`
- [ ] `[Manual]` Filter `?role=pic_kampus` dan `?search=<nama/email>` → hasil benar
- [ ] `[Hybrid]` Ubah role lewat Django admin → flag staff/superuser tersinkron (cek di admin setelah save)

## 6. Katalog: Services, Packages, Inventory, Galleries

- [ ] `[Manual]` Kategori dibuat → slug terisi otomatis; layanan aktif vs nonaktif: publik hanya lihat aktif, admin lihat semua (juga berlaku: barang inventaris nonaktif, album galeri belum terbit)
- [ ] `[Manual]` Paket dengan 2 items tersimpan & terbaca kembali; PATCH items mengganti daftar; service sama 2× dalam satu paket → `400/409`
- [ ] `[Manual]` Harga negatif (layanan/paket/barang) → `400`; nama/kolom wajib kosong → `400`
- [ ] `[Manual]` `?search=` dan `?ordering=price` benar; list >20 data terpotong pagination 20/halaman (`count/next/previous`)
- [ ] `[Manual]` Upload gambar: file valid → tersimpan di `media/`; file bukan gambar / gambar rusak / file kosong → `400` (validasi Pillow)
- [ ] `[Coding]` Upload file besar & ekstensi aneh — pastikan error JSON rapi, bukan 500/traceback
- [ ] `[Manual]` Client/PIC coba POST/PATCH/DELETE katalog → `403`

## 7. Booking — `/api/bookings/`

*Detail: TC-BKG-01…12 di guide.*

- [ ] `[Manual]` Client buat booking dari layanan ×2 → `201`, `booking_code` (`BK-…`), `item_name`/`unit_price` terisi otomatis, `total_price` = 2 × harga, status `pending` — **hitung manual cobanya, jangan percaya angka di layar**
- [ ] `[Manual]` Booking dari paket → harga paket yang dipakai
- [ ] `[Manual]` Item tanpa service/package, keduanya sekaligus, `quantity` 0 → `400`
- [ ] `[Manual]` `event_end_at` ≤ `event_start_at` → `400`
- [ ] `[Manual]` Admin: `change-status` pending→confirmed (+catatan) → `200`, muncul di `status-history` dengan `changed_by` & catatan benar
- [ ] `[Manual]` Transisi tidak sah: pending→completed, completed→confirmed, cancelled→confirmed → `400`
- [ ] `[Manual]` Client ubah status bookingnya sendiri → `403`; status lewat PATCH biasa → tidak berubah
- [ ] `[Manual]` Admin buat booking wajib isi `customer`; customer ber-role staf (`admin_bkmm`) → `400`
- [ ] `[Manual]` PATCH oleh pemilik (tanggal/lokasi/items) → tersimpan & `total_price` terhitung ulang; filter `?status=pending` benar
- [ ] `[Hybrid]` Cek via Django admin: owner, item, dan riwayat status yang tercatat di DB sama dengan respons API

## 8. Pembayaran — `/api/payments/`

- [ ] `[Manual]` Client buat pembayaran DP + upload bukti untuk booking miliknya → `201`, `payment_code` (`PAY-…`), status `pending`, `verified_by/at` kosong
- [ ] `[Manual]` Bayar booking milik orang lain → `400`
- [ ] `[Manual]` Admin `verify` → `verified` dengan `verified_by/at` terisi; `reject` → `rejected`; verify/reject dua kali → `400`; client coba verify → `403`
- [ ] `[Manual]` Payload berisi `"status": "verified"` saat POST → harus tetap `pending` (field read-only)
- [ ] `[Manual]` Nominal negatif → `400`; filter `?booking=` & `?status=pending` benar
- [ ] `[Manual]` Upload bukti bukan gambar → `400`; file gambar valid tampil di `media/`

## 9. Jadwal, Grup Seniman & Reservasi Inventaris

- [ ] `[Manual]` Admin buat grup + anggota (penari/pemusik/pimpinan) → `member_count` bertambah; anggota duplikat → `400`
- [ ] `[Manual]` Jadwal terikat booking: pemilik booking bisa baca, client lain tidak; jadwal `end_at` ≤ `start_at` → `400`
- [ ] `[Manual]` Client coba buat jadwal/grup → `403`; grup aktif bisa dibaca publik
- [ ] `[Manual]` Reservasi inventaris untuk booking sendiri → `201`, status `reserved`, harga terisi otomatis; tanggal selesai < mulai / jumlah 0 / booking orang lain → `400` ketiganya

## 10. Laporan & Django Admin

- [ ] `[Manual]` Client/PIC akses `GET /api/reports/` → `403`; admin buat laporan → `201`, `generated_by` = admin yang login; periode selesai < mulai → `400`
- [ ] `[Manual]` Login `/admin/`: superadmin & admin_bkmm masuk dan melihat menu model sesuai app; client/PIC ditolak
- [ ] `[Manual]` Setiap model penting terdaftar di admin (accounts, services, packages, bookings, schedules, inventory, payments, galleries, reports) dan bisa dicari/difilter

## 11. Frontend Statis (Manual Saja — Integrasi API Belum Ada)

- [ ] `[Manual]` `frontend/index.html` tampil benar di Chrome/Firefox/Edge; tidak ada error di Console (F12), tidak ada aset 404 (CSS/JS/icon)
- [ ] `[Manual]` Navbar: link Beranda/Layanan/Galeri/Kontak menuju anchor yang benar; tombol hamburger berfungsi di layar kecil
- [ ] `[Manual]` Responsif: cek lebar 360px (HP), 768px (tablet), 1280–1920px (desktop) — tidak ada teks/komponen tumpang tindih, tidak ada scroll horizontal
- [ ] `[Manual]` Semua teks berbahasa Indonesia, tidak ada teks placeholder mentah yang tertinggal, judul/meta deskripsi sesuai
- [ ] `[Manual]` Tombol "Lihat Layanan"/"Hubungi Kami" berfungsi sebagai anchor; ikon Bootstrap Icons tampil (butuh internet untuk CDN — catat sebagai observasi bila CDN di-block)
- [ ] `[Coding]` Baca `assets/js/main.js` & `assets/css/style.css`: tidak ada `console.log` sisa debug, tidak ada URL file lokal absolut (`C:\...`) yang tertinggal

## 12. Pengujian API Generik (Berlaku untuk Semua Endpoint)

- [ ] `[Manual]` Setiap endpoint: status code sesuai (GET list/detail `200`, POST `201`, PATCH `200`, DELETE `204`, validasi `400`, belum login `401`, dilarang `403`, tidak ditemukan/milik orang `404`)
- [ ] `[Manual]` Error selalu JSON berisi pesan field yang jelas — **tidak pernah** traceback/stack-trace Django tampil ke pengguna
- [ ] `[Manual]` Input negatif: string kosong, spasi saja, angka 0/negatif, tanggal lampau, ID yang tidak ada, field wajib dihilangkan satu per satu
- [ ] `[Manual]` Input ekstrem: teks sangat panjang (mis. 10.000 karakter), `quantity` sangat besar → tidak 500, batas wajar ditolak `400`
- [ ] `[Manual]` Double-submit: klik/POST yang sama dua kali cepat (booking & pembayaran) → tidak tercipta data ganda diam-diam; bila tercipta, catat severity-nya
- [ ] `[Manual]` Pagination di semua list: halaman 1, 2, terakhir; `?page=` melebihi jumlah halaman → respons rapi (bukan 500)
- [ ] `[Hybrid]` CORS: request dari origin frontend `http://localhost:5500` diterima; origin asing ditolak browser — cek header respons di Postman/browser DevTools → Network
- [ ] `[Manual]` Performa smoke: list/detail pada puluhan baris terasa instan, tidak ada endpoint yang hang/timeout

## 13. Pengujian Keamanan Dasar (Bukan Pentest — Cukup Titik Ini)

- [ ] `[Manual]` Eskalasi privilege: client mencoba semua endpoint staf (§4) dan endpoint user (§5) → semua ditolak
- [ ] `[Coding]` Tidak ada secret yang ter-commit: `git status`, cek `.env` tidak masuk git (`git ls-files | rg env`), password/token tidak tertulis hardcoded di kode — grep: `rg -i "password\s*=|secret_key\s*="` pada kode (abaikan file test/seed demo)
- [ ] `[Coding]` Password tersimpan sebagai hash (cek di Django admin/DB: diawali `pbkdf2_…`), OTP sebagai digest (§3)
- [ ] `[Manual]` Pesan error login & forgot-password tidak membocorkan "email terdaftar atau tidak"
- [ ] `[Manual]` Setelah logout/ganti password/reset password, token lama tidak bisa dipakai lagi (§3)
- [ ] `[Manual]` Data milik user lain tidak bocor lewat list, detail, filter, maupun pencarian

## 14. Bagian Coding QA (Otomatisasi & Verifikasi Kode)

QA coding di proyek ini = **menjalankan dan menjaga test otomatis**, bukan menulis fitur. Titik-titiknya:

- [ ] `[Coding]` **Jalankan full suite tiap sesi:** `cd backend` → `python manage.py test -v 2` → semua `OK`. Bila gagal: salin nama test + traceback ke laporan bug (jangan langsung diubah — serahkan ke developer, lalu re-test).
- [ ] `[Coding]` **Jalankan per aplikasi** saat bug ditemukan di area tertentu, mis. `python manage.py test accounts`, `... bookings`, `... payments`, `... services` — lebih cepat untuk isolasi.
- [ ] `[Coding]` **Cakupan existing** (catat di laporan): `accounts/tests.py` + `test_otp.py` (role, OTP), `bookings/tests.py` (booking & transisi status), `payments/tests.py` (verifikasi), `services/tests.py` (katalog publik). Area yang test otomatisnya belum ada/belum lengkap — `packages`, `schedules`, `inventory`, `galleries`, `reports`, upload file — wajib diuji manual dan diusulkan test barunya ke developer (formatnya meniru test yang sudah ada).
- [ ] `[Coding]` **Usulkan satu test otomatis untuk setiap bug yang diperbaiki** (regression test): bug manual yang tidak dibuatkan test akan terulang diam-diam. QA menulis skenario di laporan bug; developer mengimplementasikan test-nya.
- [ ] `[Coding]` `python manage.py check` + `makemigrations --check --dry-run` bersih (§1)
- [ ] `[Coding]` Code-reading seperlunya saat bug janggal: buka `views.py`/`serializers.py`/`permissions.py`/`services.py` area terkait, cari: permission yang hilang, validasi yang hanya ada di frontend, perhitungan harga yang dipercaya dari input client, `print()`/debug tertinggal. Temuan dicatat sebagai bukti di laporan bug — perbaikan tetap oleh developer.
- [ ] `[Coding]` Cek konsistensi: `ERD.mmd` & `sistemflow.mmd` vs model aktual; README vs endpoint aktual; bila tidak sama → bug dokumentasi (severity Low, tapi tetap dilaporkan).

## 15. Teknik Manual Selain Klik-Skenario Biasa

- [ ] **Positive testing:** skenario benar sesuai guide §4 — semua harus `Pass`.
- [ ] **Negative testing:** input salah/kosong/duplikat/transisi tidak sah di §3–§10 — semua harus ditolak dengan pesan jelas.
- [ ] **Boundary testing:** nilai tepat di batas — `quantity` 1 vs 0, OTP percobaan ke-4 vs ke-5, cooldown detik ke-59 vs ke-61, harga 0 vs negatif, tanggal selesai = tanggal mulai.
- [ ] **Exploratory testing:** setelah skenario resmi selesai, jelajahi 15–30 menit per modul mengikuti insting: "apa yang terjadi kalau…?" (urutkan acak, hapus data yang sedang dipakai lain, kirim dua request bersamaan).
- [ ] **Regression testing:** setiap bug selesai diperbaiki → (a) ulangi langkah reproduksi bug itu (*re-test*), (b) jalankan full suite + kasus P1 di sekitar area yang diubah (*regression*), (c) smoke test §2.
- [ ] **Compatibility:** frontend & Browsable API dibuka di ≥2 browser berbeda; Postman vs browser untuk endpoint yang sama.

## 16. Titik Rawan Bug di Proyek Ini (Cari di Sini Dulu)

Bug-bug berikut adalah *observasi dari guide §6* — uji dan catat, **jangan langsung vonis bug** sebelum keputusan tim, tapi jangan diamkan:

| # | Titik rawan | Yang dicek QA |
|---|---|---|
| R-1 | Nominal pembayaran bisa melebihi total booking | Buat pembayaran > total → bila diterima, catat sebagai temuan bisnis |
| R-2 | Pemilik bisa PATCH/DELETE bookingnya sendiri, termasuk yang sudah `confirmed` | Coba edit/hapus booking confirmed sebagai client → catat |
| R-3 | Reservasi tidak memeriksa `stock_total` & tanggal tumpang-tindih | Reservasi melebihi stok / bentrok tanggal → catat |
| R-4 | Jadwal tidak memeriksa grup yang sama di jam bersamaan | Buat 2 jadwal grup sama jam sama → catat |
| R-5 | Token DRF tidak kedaluwarsa (hanya dicabut saat logout/ganti password) | Konfirmasi perilaku ini ke tim, catat risikonya |
| R-6 | Status pembayaran `expired` ada, tapi tidak ada kedaluwarsa otomatis | Catat sebagai gap |
| R-7 | Upload gambar/file (layanan, galeri, bukti bayar) | File bukan gambar, file raksasa, nama file aneh → harus `400`, bukan 500 |
| R-8 | Harga & total dihitung server | Coba selipkan `total_price`/`unit_price` buatan di payload booking → server harus menghitung ulang, bukan percaya input |
| R-9 | Field read-only yang bisa diselipkan (`status`, `role`, `verified_by`, `booking_code`) | Selipkan di POST/PATCH tiap modul → harus diabaikan server |
| R-10 | Slug kategori duplikat / nama layanan duplikat | Buat duplikat → harus ditolak rapi, bukan 500 |

## 17. Alur Kerja Bug (Dari Temuan Sampai Tutup)

1. **Temukan & buktikan** — ulangi langkahnya minimal 2×; pastikan bukan salah akun/token/salah server yang jalan. `[Hybrid]`
2. **Catat bukti** — screenshot, respons JSON (status code + body), akun/role, commit/branch, tanggal. `[Manual]`
3. **Tulis laporan bug** dengan template §18, beri *Severity* dan *Priority* (§19), tautkan ID kasus (TC-…). `[Manual]`
4. **Kirim ke developer pemilik area** (GitHub Issue / branch `fix`): backend & API → Kimi, tampilan frontend → Oliv. QA tidak memperbaiki kode produksi. `[Manual]`
5. **Setelah diperbaiki:** *re-test* langkah reproduksi (harus berubah jadi benar), lalu *regression* area sekitarnya + full suite (§14–15). `[Hybrid]`
6. **Tutup / tolak:** bug *Verified* (sudah benar) ditutup dengan bukti; bug yang ternyata "memang begitu keputusannya" ditutup sebagai *Wontfix/By Design* dengan catatan keputusan tim. Bug yang masih muncul kembali → buka lagi dengan bukti baru.
7. **Update catatan:** isi log eksekusi §20 dan `docs/changelog.md` bila berubah perilaku.

### Aturan menulis laporan yang baik

- Satu bug = satu laporan. Jangan gabung "login error sekalian booking error".
- Judul = gejala, bukan penyebab: `[QA][auth] Register PIC tanpa campus_name berhasil dibuat` ✔, bukan "perbaiki validasi" ✘.
- Langkah reproduksi harus bisa diikuti orang lain sampai persis: akun apa, token dari mana, payload apa. Jangan tulis "lalu error".
- Bedakan **bug** (tidak sesuai spesifikasi) vs **observasi/gap** (§16, keputusan tim dulu) vs **usulan** (fitur belum ada). Ketiganya dicatat, labelnya dibedakan.

## 18. Template Laporan Bug (GitHub Issue)

```text
Judul: [QA][<area>] <gejala singkat>   (contoh: [QA][booking] Total booking paket tidak sama dengan harga paket × qty)
Severity: Critical / High / Medium / Low
Priority: P1 / P2 / P3
Lingkungan: branch/commit …, OS, browser/Postman, tanggal, server port
Akun/role: … (token sudah di-masak ulang / tidak — jangan tempel token asli ke issue publik)
Langkah reproduksi:
  1. Login sebagai …
  2. POST /api/bookings/ dengan body …
  3. …
Hasil diharapkan: …
Hasil aktual: …
Bukti: status code + body JSON / screenshot / potongan log server
ID kasus terkait: TC-…
Usulan test otomatis: … (skenario yang harus lolos setelah diperbaiki)
```

## 19. Severity vs Priority

| Tingkat | Severity (seberapa parah rusaknya) | Priority (seberapa cepat dikerjakan) |
|---|---|---|
| 1 | **Critical** — sistem tidak bisa dipakai / bocor hak akses (publik bisa jadi admin, data orang lain terbaca) | **P1** — kerjakan sekarang, blokir demo/rilis |
| 2 | **High** — fitur inti salah (booking/payment/status/OTP) | **P1/P2** — sebelum rilis |
| 3 | **Medium** — validasi hilang, data tidak konsisten, pesan error menyesatkan | **P2** — sebelum rilis bila sempat, catat |
| 4 | **Low** — tampilan, typo, pesan kurang rapi, tanpa dampak fungsi | **P3** — backlog |

Contoh: bug Critical tapi hanya di halaman jarang dipakai bisa Priority-nya P2; bug Low di beranda (tulisan salah) bisa Priority P2 karena terlihat semua orang. Severity ≠ Priority — tulis keduanya.

## 20. Pencatatan Hasil & Exit Criteria

**Log eksekusi (isi per sesi):**

| Tanggal | Commit/Branch | Tester | ID kasus | Hasil (Pass/Fail/Blocked) | Bukti | Bug # |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |

**Fitur boleh dinyatakan selesai uji bila:**

- [ ] Semua kasus P1 (auth/OTP, RBAC, booking, pembayaran) berstatus *Pass*, atau bugnya tercatat & diterima tim sebagai risiko
- [ ] Tidak ada bug Critical/High yang masih terbuka
- [ ] Test otomatis full suite tetap `OK` pada commit yang diuji (tidak ada regresi)
- [ ] Halaman regresi §15 selesai untuk area yang berubah
- [ ] Laporan hasil uji terisi: total kasus, Pass/Fail/Blocked, daftar bug terbuka + statusnya, commit yang diuji, nama penguji & tanggal

**Definition of Done QA per bug:** reproduksi jelas → dilaporkan → diperbaiki developer → re-test lulus → regression lulus → ditutup dengan bukti. Bug belum melewati langkah ini = belum selesai, walau developer bilang "sudah diperbaiki".

---

### Ringkasan 1 Halaman (Tempel di Meja)

1. `[Coding]` Tarik kode terbaru, catat commit → `check` → migrasi → full test `OK`.
2. `[Manual]` Smoke §2 (4 role, 1 katalog, 1 booking, 1 pembayaran, 1 frontend).
3. `[Manual]` Jalankan kasus guide §4 per modul + negatif & batasnya (§15).
4. `[Manual]` Jelajahi titik rawan §16 — catat sebagai bug atau observasi.
5. `[Hybrid]` Tiap temuan: buktikan 2× → bukti → laporan §18 → re-test → regression.
6. `[Coding]` Setiap bug yang diperbaiki wajib punya test otomatis penjaga (§14).
7. Selesai hanya bila exit criteria §20 terpenuhi — bukan bila "fiturnya sudah jadi".

*Dokumen hidup: perbarui bila endpoint, role, atau aturan bisnis berubah, dan catat di `docs/changelog.md`.*
