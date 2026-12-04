/**
 * WEB-BKMM — Entry point JavaScript frontend.
 *
 * Tahap saat ini hanya menyiapkan konfigurasi dasar. Fungsi untuk memanggil
 * REST API, autentikasi, katalog, booking, dan dashboard akan ditambahkan
 * pada tahap implementasi berikutnya.
 */

const BKMM = {
  apiBaseUrl: '/api/v1',
};

// Ekspos konfigurasi agar modul halaman dapat menggunakannya nanti.
window.BKMM = BKMM;
