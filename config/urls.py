from django.conf import settings
from django.contrib import admin
from django.urls import include, path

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
