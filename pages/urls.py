"""Routing halaman web WEB-BKMM (server-rendered Django template)."""

from django.urls import path

from . import views_auth, views_customer, views_invoice, views_kelola

app_name = 'pages'

urlpatterns = [
    # --- Publik & autentikasi ---
    path('', views_auth.home, name='home'),
    path('login/', views_auth.login_page, name='login'),
    path('logout/', views_auth.logout_page, name='logout'),
    path('register/', views_auth.register_page, name='register'),
    path('register/verify/', views_auth.verify_page, name='verify'),
    path('forgot-password/', views_auth.forgot_password_page, name='forgot_password'),
    path('forgot-password/verify/', views_auth.forgot_password_verify_page, name='forgot_password_verify'),
    path('forgot-password/reset/', views_auth.forgot_password_reset_page, name='forgot_password_reset'),
    path('terms/', views_auth.terms_page, name='terms'),
    path('developer/', views_auth.developer_page, name='developer'),

    # --- Pelanggan ---
    path('catalog/', views_customer.catalog, name='catalog'),
    path('galeri/', views_customer.galeri, name='galeri'),
    path('galeri/<int:pk>/', views_customer.galeri_detail, name='galeri_detail'),
    path('booking/', views_customer.booking_create, name='booking_create'),
    path('orders/', views_customer.order_list, name='order_list'),
    path('orders/<int:pk>/', views_customer.order_detail, name='order_detail'),
    path('orders/<int:pk>/invoice/', views_invoice.invoice_download, name='order_invoice'),
    path('orders/<int:pk>/ulasan/', views_customer.review_submit, name='review_submit'),
    path('peminjaman-kampus/', views_customer.campus_loans, name='campus_loans'),
    path('peminjaman-kampus/<int:pk>/batal/', views_customer.campus_loan_cancel, name='campus_loan_cancel'),
    path('inventaris-kampus/', views_customer.campus_inventory, name='campus_inventory'),
    path('profile/', views_customer.profile, name='profile'),

    # --- Panel kelola (staf) ---
    path('kelola/', views_kelola.dashboard, name='kelola_dashboard'),
    path('kelola/layanan/', views_kelola.services, name='kelola_services'),
    path('kelola/paket/', views_kelola.packages, name='kelola_packages'),
    path('kelola/pesanan/', views_kelola.bookings, name='kelola_bookings'),
    path('kelola/jadwal/', views_kelola.schedules, name='kelola_schedules'),
    path('kelola/inventaris/', views_kelola.inventory, name='kelola_inventory'),
    path('kelola/peminjaman-kampus/', views_kelola.campus_loans, name='kelola_campus_loans'),
    path('kelola/pembayaran/', views_kelola.payments, name='kelola_payments'),
    path('kelola/ulasan/', views_kelola.reviews, name='kelola_reviews'),
    path('kelola/galeri/', views_kelola.galleries, name='kelola_galleries'),
    path('kelola/laporan/', views_kelola.reports, name='kelola_reports'),
    path('kelola/pengguna/', views_kelola.users, name='kelola_users'),
]
