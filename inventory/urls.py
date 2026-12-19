"""Routing URL API untuk aplikasi inventory."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import InventoryCategoryViewSet, InventoryItemViewSet, InventoryReservationViewSet

router = DefaultRouter()
router.register("categories", InventoryCategoryViewSet, basename="inventory-category")
router.register("items", InventoryItemViewSet, basename="inventory-item")
router.register("reservations", InventoryReservationViewSet, basename="inventory-reservation")

urlpatterns = [path("", include(router.urls))]
