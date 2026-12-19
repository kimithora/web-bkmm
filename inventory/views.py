"""API inventaris (publik baca katalog) dan reservasi (pemilik booking/staf)."""

from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated, SAFE_METHODS

from accounts.permissions import IsAdminLevel

from .models import InventoryCategory, InventoryItem, InventoryReservation
from .serializers import (
    InventoryCategorySerializer,
    InventoryItemSerializer,
    InventoryReservationSerializer,
)


class _CatalogViewSet(viewsets.ModelViewSet):
    filter_backends = [SearchFilter, OrderingFilter]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsAdminLevel()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        has_is_active = any(f.name == "is_active" for f in qs.model._meta.fields)
        if (
            has_is_active
            and self.request.method in SAFE_METHODS
            and not (user.is_authenticated and user.is_admin_level)
        ):
            qs = qs.filter(is_active=True)
        return qs


class InventoryCategoryViewSet(_CatalogViewSet):
    queryset = InventoryCategory.objects.all()
    serializer_class = InventoryCategorySerializer
    search_fields = ["name", "description"]


class InventoryItemViewSet(_CatalogViewSet):
    queryset = InventoryItem.objects.select_related("category").all()
    serializer_class = InventoryItemSerializer
    search_fields = ["sku", "name", "description"]
    ordering_fields = ["rental_price_per_day", "name", "created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category_id=category)
        return qs


class InventoryReservationViewSet(viewsets.ModelViewSet):
    queryset = InventoryReservation.objects.select_related("booking", "item").all()
    serializer_class = InventoryReservationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [OrderingFilter]
    ordering_fields = ["reserved_from", "created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_admin_level:
            qs = qs.filter(booking__customer=self.request.user)
        booking = self.request.query_params.get("booking")
        if booking:
            qs = qs.filter(booking_id=booking)
        return qs
