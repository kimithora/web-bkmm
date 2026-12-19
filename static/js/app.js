/**
 * WEB-BKMM — perilaku dasar tampilan: overlay loading, sidebar mobile,
 * dan penutupan loading setelah halaman siap.
 */
(function () {
  "use strict";

  function onReady() {
    // Sembunyikan overlay loading.
    var overlay = document.getElementById("loadingOverlay");
    if (overlay) overlay.classList.add("is-hidden");

    // Toggle sidebar (mobile).
    var sidebar = document.getElementById("sidebar");
    var toggler = document.getElementById("menuToggle");
    var shade = document.getElementById("sidebarOverlay");

    function closeSidebar() {
      if (sidebar) sidebar.classList.remove("open");
      if (shade) shade.classList.remove("show");
    }

    function toggleSidebar() {
      if (!sidebar) return;
      sidebar.classList.toggle("open");
      if (shade) shade.classList.toggle("show", sidebar.classList.contains("open"));
    }

    if (toggler) toggler.addEventListener("click", toggleSidebar);
    if (shade) shade.addEventListener("click", closeSidebar);
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeSidebar();
    });

    // Auto-dismiss alert pesan Django setelah 6 detik.
    document.querySelectorAll(".alert:not(.alert-dismissible)").forEach(function (alert) {
      window.setTimeout(function () {
        alert.style.transition = "opacity .4s ease";
        alert.style.opacity = "0";
        window.setTimeout(function () { alert.remove(); }, 400);
      }, 6000);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", onReady);
  } else {
    onReady();
  }
})();
