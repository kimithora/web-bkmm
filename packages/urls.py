"""Routing URL API untuk aplikasi packages."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ServicePackageViewSet

router = DefaultRouter()
router.register("", ServicePackageViewSet, basename="service-package")

urlpatterns = [path("", include(router.urls))]
