"""API katalog layanan: publik bisa membaca, staf (admin level) menulis."""

from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, SAFE_METHODS

from accounts.permissions import IsAdminLevel

from .models import Service, ServiceCategory
from .serializers import ServiceCategorySerializer, ServiceSerializer


class _CatalogViewSet(viewsets.ModelViewSet):
    """Baca publik (hanya item aktif), tulis khusus admin level."""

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


class ServiceCategoryViewSet(_CatalogViewSet):
    queryset = ServiceCategory.objects.all()
    serializer_class = ServiceCategorySerializer
    search_fields = ["name", "description"]
    ordering_fields = ["name", "created_at"]


class ServiceViewSet(_CatalogViewSet):
    queryset = Service.objects.select_related("category").all()
    serializer_class = ServiceSerializer
    search_fields = ["name", "description"]
    ordering_fields = ["price", "created_at", "name"]

    def get_queryset(self):
        qs = super().get_queryset()
        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category_id=category)
        return qs
