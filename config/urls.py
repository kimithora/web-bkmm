from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    # Halaman web (server-rendered) — urutan pertama agar rute halaman menang.
    path('', include('pages.urls')),

    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/services/', include('services.urls')),
    path('api/packages/', include('packages.urls')),
    path('api/bookings/', include('bookings.urls')),
    path('api/schedules/', include('schedules.urls')),
    path('api/inventory/', include('inventory.urls')),
    path('api/payments/', include('payments.urls')),
    path('api/galleries/', include('galleries.urls')),
    path('api/reports/', include('reports.urls')),
]

if settings.DEBUG:
    from django.conf.urls.static import static

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    # Production (mis. PythonAnywhere dengan DEBUG=False): WhiteNoise hanya
    # menyajikan STATIC_ROOT, bukan file upload pengguna di MEDIA_ROOT. Rute
    # fallback ini membuat /media/... tetap dilayani walaupun mapping "Static
    # files" di dashboard PythonAnywhere belum diatur. Untuk performa terbaik,
    # tetap arahkan /media/ ke /home/<username>/web-bkmm/media di dashboard.
    _media_prefix = settings.MEDIA_URL.lstrip('/')
    urlpatterns += [
        re_path(
            rf'^{_media_prefix}(?P<path>.*)$',
            serve,
            {'document_root': settings.MEDIA_ROOT},
        ),
    ]
