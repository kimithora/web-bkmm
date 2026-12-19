"""Konfigurasi aplikasi pages (halaman web WEB-BKMM)."""

from django.apps import AppConfig


class PagesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pages'
    label = 'pages'
    verbose_name = 'Halaman Web'
