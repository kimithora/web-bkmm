# LAREH — Pemetaan Fitur ke Lokasi Kode

Dokumen ini memetakan **50 fitur/aksi** yang **teridentifikasi pada source code aktual** repository `web-bkmm` (audit 2026-04-08; verifikasi 2026-12-29), dikelompokkan ke dalam 12 area fungsional. Path ditulis relatif dari root repository.

## Catatan Audit
- Sumber kebenaran: source code aktual.
- Frontend utama adalah **Django template server-rendered** (`templates/`) dengan aset statis `static/css/style.css`, `static/css/lareh-theme.css`, dan `static/js/script.js`.
- `static/js/script.js` dan `static/css/style.css` berukuran besar dan tampak memuat aset bundel/vendor (Bootstrap/ikon) beserta potongan skrip custom; hal ini dicatat sebagai temuan audit, bukan asumsi detail internal vendor.
- API REST DRF tersedia di `/api/*`, namun sebagian besar alur UI utama diproses langsung oleh view Django (`pages/*`).

## 1. Autentikasi dan Manajemen Akun

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Beranda publik | Menampilkan landing page, CTA login/daftar/katalog | `templates/home.html`, `templates/base.html` | `static/js/script.js` (loading/sidebar/alert global) | `pages/views_auth.py:home`, `pages/urls.py` | - | `/` (`pages:home`) |
| Login web | Login username/email + password, redirect by role/next | `templates/auth/login.html` | `static/js/script.js` (global) | `pages/views_auth.py:login_page`, `pages/helpers.py:home_for,is_safe_next`, `accounts/services.py:find_user_by_identifier,log_security_event` | `accounts.User`, `accounts.SecurityAuditLog` | `/login/` |
| Logout web | Logout sesi Django | (link/menu di `templates/base.html`) | - | `pages/views_auth.py:logout_page` | `accounts.SecurityAuditLog` | `/logout/` |
| Registrasi publik | Daftar akun `client`/`pic_kampus`, validasi, kirim OTP | `templates/auth/register.html` | `static/js/script.js` (validasi form register, toggle role PIC) | `pages/views_auth.py:register_page`, `accounts/serializers.py:RegisterSerializer`, `accounts/services.py:create_user_account,issue_otp_challenge,send_otp_email` | `accounts.User`, `accounts.UserProfile`, `accounts.EmailOTPChallenge` | `/register/` |
| Verifikasi OTP registrasi | Aktivasi akun setelah OTP valid | `templates/auth/verify.html` | `static/js/script.js` (global) | `pages/views_auth.py:verify_page`, `accounts/services.py:verify_otp,log_security_event` | `accounts.EmailOTPChallenge`, `accounts.SecurityAuditLog`, `accounts.User` | `/register/verify/` |
| Lupa password (minta OTP) | Kirim OTP reset password (respons generik anti-enumeration) | `templates/auth/forgot_password.html` | `static/js/script.js` (global) | `pages/views_auth.py:forgot_password_page`, `accounts/services.py:issue_otp_challenge,send_otp_email` | `accounts.EmailOTPChallenge`, `accounts.User` | `/forgot-password/` |
| Verifikasi OTP reset password | Verifikasi OTP dan terbitkan reset token sesi | `templates/auth/forgot_password_verify.html` | `static/js/script.js` (global) | `pages/views_auth.py:forgot_password_verify_page`, `accounts/services.py:verify_otp,issue_password_reset_token` | `accounts.EmailOTPChallenge` | `/forgot-password/verify/` |
| Konfirmasi password baru | Set password baru dengan reset token | `templates/auth/forgot_password_reset.html` | `static/js/script.js` (global) | `pages/views_auth.py:forgot_password_reset_page`, `accounts/services.py:confirm_password_reset` | `accounts.User`, `accounts.EmailOTPChallenge` | `/forgot-password/reset/` |
| Syarat & ketentuan | Render markdown Terms and Conditions | `templates/pages/terms.html` | - | `pages/views_auth.py:terms_page` | - (sumber: `Terms and Conditions.md`) | `/terms/` |
| API Register + OTP | Endpoint API registrasi/verifikasi/resend OTP | - (JSON API) | - | `accounts/views.py` (`RegisterView`, `VerifyRegistrationView`, `ResendRegistrationOTPView`), `accounts/urls.py` | `User`, `UserProfile`, `EmailOTPChallenge` | `/api/auth/register/`, `/api/auth/verify-registration/`, `/api/auth/resend-registration-otp/` |
| API Login/Logout/Me/Password | Token auth DRF, profil, ganti password | - | - | `accounts/views.py` (`LoginView`, `LogoutView`, `MeView`, `ChangePasswordView`, `Forgot/Verify/Confirm/Resend` reset), `accounts/urls.py` | `User`, `Token` DRF, `SecurityAuditLog` | `/api/auth/login/`, `/api/auth/logout/`, `/api/auth/me/`, `/api/auth/change-password/`, `/api/auth/forgot-password/`, dll. |

## 2. Profil Pengguna

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Lihat/edit profil web | Update data diri, upload rekomendasi PIC, ganti password | `templates/customer/profile.html` | `static/js/script.js` (global) | `pages/views_customer.py:profile`, `pages/decorators.py:login_required_page` | `accounts.User`, `accounts.UserProfile` | `/profile/` |
| Profil API | GET/PATCH profil sendiri | - | - | `accounts/views.py:MeView` | `User`, `UserProfile` | `/api/auth/me/` |

## 3. Katalog, Layanan, Paket

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Katalog publik/customer | Tampilkan layanan aktif, paket aktif, item inventaris sewa aktif | `templates/customer/catalog.html` | `static/js/script.js` (global) | `pages/views_customer.py:catalog` | `services.Service`, `services.ServiceCategory`, `packages.ServicePackage`, `packages.PackageItem`, `inventory.InventoryItem` | `/catalog/` |
| Kelola layanan (staf) | CRUD layanan + kategori | `templates/kelola/services.html` | `static/js/script.js` (global) | `pages/views_kelola.py:services`, `pages/decorators.py:staff_required_page` | `services.Service`, `services.ServiceCategory` | `/kelola/layanan/` |
| Kelola paket (staf) | CRUD paket + item paket | `templates/kelola/packages.html` | `static/js/script.js` (global) | `pages/views_kelola.py:packages` | `packages.ServicePackage`, `packages.PackageItem`, `services.Service` | `/kelola/paket/` |
| API layanan/kategori | CRUD API katalog layanan | - | - | `services/views.py`, `services/urls.py`, `services/serializers.py`, `services/permissions.py` | `ServiceCategory`, `Service` | `/api/services/categories/`, `/api/services/` |
| API paket | CRUD API paket | - | - | `packages/views.py`, `packages/urls.py`, `packages/serializers.py` | `ServicePackage`, `PackageItem` | `/api/packages/` |

## 4. Booking / Pemesanan

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Buat pesanan (web) | Buat booking layanan/paket/inventaris sewa | `templates/customer/booking.html` | `static/js/script.js` (logika form booking: toggle source type, validasi client-side) | `pages/views_customer.py:booking_create`, `pages/views_customer.py:_aware` | `bookings.Booking`, `bookings.BookingItem`, `bookings.BookingStatusHistory`, `inventory.InventoryReservation` | `/booking/` |
| Daftar pesanan saya | Lihat riwayat pesanan milik user | `templates/customer/orders.html` | `static/js/script.js` (global) | `pages/views_customer.py:order_list` | `Booking`, `Payment` | `/orders/` |
| Detail pesanan | Lihat detail, item, histori status, pembayaran, review | `templates/customer/order_detail.html` | `static/js/script.js` (global) | `pages/views_customer.py:order_detail` | `Booking`, `BookingItem`, `BookingStatusHistory`, `Payment`, `Review`, `InventoryReservation` | `/orders/<pk>/` |
| Kelola pesanan (staf) | Filter, ubah status booking | `templates/kelola/bookings.html` | `static/js/script.js` (global) | `pages/views_kelola.py:bookings` | `Booking`, `BookingStatusHistory` | `/kelola/pesanan/` |
| API booking | CRUD + ubah status + histori status | - | - | `bookings/views.py` (`change_status`, `status_history`), `bookings/urls.py`, `bookings/serializers.py`, `bookings/services.py` | `Booking`, `BookingItem`, `BookingStatusHistory` | `/api/bookings/`, `/api/bookings/{id}/change-status/`, `/api/bookings/{id}/status-history/` |

## 5. Review / Ulasan + Sentimen

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Kirim/edit ulasan pelanggan | Ulasan untuk booking completed; hitung sentimen | Form pada `templates/customer/order_detail.html` (tombol/link ulasan) | `static/js/script.js` (global) | `pages/views_customer.py:review_submit`, `bookings/sentiment.py:analyze,label_id` | `bookings.Review`, `bookings.Booking` | `/orders/<pk>/ulasan/` |
| Monitoring ulasan staf | Lihat ringkasan sentimen dan daftar ulasan | `templates/kelola/reviews.html` | `static/js/script.js` (global) | `pages/views_kelola.py:reviews` | `Review`, `Booking` | `/kelola/ulasan/` |

## 6. Jadwal

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Kelola jadwal & grup seniman | CRUD grup, anggota, jadwal | `templates/kelola/schedules.html` | `static/js/script.js` (global) | `pages/views_kelola.py:schedules` | `schedules.ArtistGroup`, `schedules.GroupMember`, `schedules.Schedule`, `bookings.Booking` | `/kelola/jadwal/` |
| API schedules/groups/members | CRUD API jadwal | - | - | `schedules/views.py`, `schedules/urls.py`, `schedules/serializers.py` | `ArtistGroup`, `GroupMember`, `Schedule` | `/api/schedules/groups/`, `/api/schedules/members/`, `/api/schedules/` |

## 7. Inventaris dan Reservasi

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Kelola inventaris (staf) | CRUD kategori & item inventaris | `templates/kelola/inventory.html` | `static/js/script.js` (global) | `pages/views_kelola.py:inventory` | `inventory.InventoryCategory`, `inventory.InventoryItem` | `/kelola/inventaris/` |
| Inventaris kampus PIC | PIC melihat/kelola item kampus sendiri (sesuai implementasi view) | `templates/customer/campus_inventory.html` | `static/js/script.js` (global) | `pages/views_customer.py:campus_inventory`, `pages/decorators.py:pic_kampus_page` | `InventoryItem`, `InventoryCategory` | `/inventaris-kampus/` |
| API inventaris | CRUD kategori/item/reservasi | - | - | `inventory/views.py`, `inventory/urls.py`, `inventory/serializers.py` | `InventoryCategory`, `InventoryItem`, `InventoryReservation` | `/api/inventory/categories/`, `/api/inventory/items/`, `/api/inventory/reservations/` |

## 8. Peminjaman Antar-Kampus

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Pengajuan peminjaman PIC | PIC mengajukan peminjaman barang kampus lain | `templates/customer/campus_loans.html` | `static/js/script.js` (global) | `pages/views_customer.py:campus_loans`, `pages/decorators.py:pic_kampus_page` | `inventory.CampusLoan`, `inventory.InventoryItem`, `accounts.UserProfile` | `/peminjaman-kampus/` |
| Batal peminjaman PIC | PIC membatalkan pengajuan miliknya | (aksi dari halaman campus loans) | - | `pages/views_customer.py:campus_loan_cancel` | `CampusLoan` | `/peminjaman-kampus/<pk>/batal/` |
| Kelola peminjaman staf | Staf melihat/menyetujui/menolak/memperbarui status peminjaman | `templates/kelola/campus_loans.html` | `static/js/script.js` (global) | `pages/views_kelola.py:campus_loans` | `CampusLoan`, `InventoryItem`, `User` | `/kelola/peminjaman-kampus/` |
| API peminjaman kampus | **Belum ditemukan endpoint DRF khusus** di `inventory/urls.py` | - | - | - | `CampusLoan` (model ada) | Belum tersedia (hanya web page view) |

## 9. Pembayaran dan Invoice

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Pembayaran oleh customer | Upload bukti pembayaran DP/pelunasan pada detail order | `templates/customer/order_detail.html` | `static/js/script.js` (global) | `pages/views_customer.py:order_detail` (POST action pembayaran) | `payments.Payment`, `bookings.Booking` | `/orders/<pk>/` (POST) |
| Verifikasi pembayaran staf | Verifikasi/tolak pembayaran | `templates/kelola/payments.html` | `static/js/script.js` (global) | `pages/views_kelola.py:payments` | `Payment`, `User` | `/kelola/pembayaran/` |
| Invoice/kwitansi | Tampilkan/download invoice pesanan | `templates/invoices/invoice.html` | - | `pages/views_invoice.py:invoice_download`, `pages/urls.py` | `Booking`, `Payment`, `BookingItem` | `/orders/<pk>/invoice/` |
| API pembayaran | CRUD + verify/reject action | - | - | `payments/views.py` (`verify`, `reject`), `payments/urls.py`, `payments/services.py` | `Payment` | `/api/payments/`, `/api/payments/{id}/verify/`, `/api/payments/{id}/reject/` |

## 10. Galeri

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Galeri publik | Daftar album terbit | `templates/customer/galeri.html` | `static/js/script.js` (global) | `pages/views_customer.py:galeri` | `galleries.GalleryAlbum` | `/galeri/` |
| Detail album galeri | Lihat foto album, lightbox modal | `templates/customer/galeri_detail.html` | `static/js/script.js` (lightbox galeri) | `pages/views_customer.py:galeri_detail` | `GalleryAlbum`, `GalleryImage` | `/galeri/<pk>/` |
| Kelola galeri staf | CRUD album/foto galeri | `templates/kelola/galleries.html` | `static/js/script.js` (global) | `pages/views_kelola.py:galleries` | `GalleryAlbum`, `GalleryImage` | `/kelola/galeri/` |
| API galeri | CRUD album & image | - | - | `galleries/views.py`, `galleries/urls.py`, `galleries/serializers.py` | `GalleryAlbum`, `GalleryImage` | `/api/galleries/albums/`, `/api/galleries/images/` |

## 11. Dashboard, Laporan, Users

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Dashboard staf | Ringkasan metrik operasional | `templates/kelola/dashboard.html` | `static/js/script.js` (global) | `pages/views_kelola.py:dashboard` | `Booking`, `Payment`, `Schedule`, dll. | `/kelola/` |
| Laporan staf | Ringkasan/generate laporan | `templates/kelola/reports.html` | `static/js/script.js` (global) | `pages/views_kelola.py:reports` | `reports.Report`, data agregasi booking/payment/inventory/schedule | `/kelola/laporan/` |
| Kelola pengguna | Lihat/kelola user (terbatas sesuai implementasi) | `templates/kelola/users.html` | `static/js/script.js` (global, toggle role PIC di form) | `pages/views_kelola.py:users`, `accounts/views.py:AdminUserViewSet` | `User`, `UserProfile` | `/kelola/pengguna/`, `/api/auth/users/` |
| API reports | CRUD report API | - | - | `reports/views.py`, `reports/urls.py`, `reports/serializers.py` | `Report` | `/api/reports/` |

## 12. Halaman/Utilitas Pendukung

| Fitur | Fungsi | HTML/Template | JavaScript | Python (View/Service/URL) | Model | API/URL |
|---|---|---|---|---|---|---|
| Layout global | Navbar/sidebar/topbar/footer, pesan Django | `templates/base.html` | `static/js/script.js` | semua view pages | - | semua halaman web |
| Dekorator akses halaman | Guard login/customer/PIC/staff/superadmin | - | - | `pages/decorators.py` | `accounts.Role` | dipakai di `pages/views_*.py` |
| Helper redirect aman | `home_for`, `is_safe_next` | - | - | `pages/helpers.py` | - | dipakai auth flow |
| Admin Django | CRUD model via admin site | Django admin templates | Django admin assets | `*/admin.py`, `config/urls.py` | semua model terdaftar | `/admin/` |

## Temuan Kesenjangan (berdasarkan audit)
- Model `inventory.CampusLoan` ada, UI web ada, tetapi **endpoint API DRF khusus campus loan tidak ditemukan**.
- Fitur "Analytics/NLP" yang ada saat ini adalah **analisis sentimen berbasis leksikon** (`bookings/sentiment.py`), bukan model ML/DL terlatih.
- Aset `static/css/style.css` dan `static/js/script.js` berisi bundel besar; pemisahan kode custom/vendor belum modular.
- Ada file uji (`*/tests.py`, `pages/test_*.py`, `accounts/test_otp.py`) namun cakupan pengujian otomatis perlu verifikasi lebih lanjut.
