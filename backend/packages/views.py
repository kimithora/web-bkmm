"""API paket bundel: publik membaca paket aktif, staf menulis."""

from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, SAFE_METHODS

from accounts.permissions import IsAdminLevel

from .models import ServicePackage
from .serializers import ServicePackageSerializer


class ServicePackageViewSet(viewsets.ModelViewSet):
    queryset = ServicePackage.objects.prefetch_related("items__service").all()
    serializer_class = ServicePackageSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["name", "description"]
    ordering_fields = ["price", "created_at", "name"]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsAdminLevel()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if self.request.method in SAFE_METHODS and not (
            user.is_authenticated and user.is_admin_level
        ):
            qs = qs.filter(is_active=True)
        return qs
