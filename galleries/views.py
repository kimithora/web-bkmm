"""API galeri: publik membaca album terbit, staf menulis."""

from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, SAFE_METHODS

from accounts.permissions import IsAdminLevel

from .models import GalleryAlbum, GalleryImage
from .serializers import GalleryAlbumSerializer, GalleryImageSerializer


class GalleryAlbumViewSet(viewsets.ModelViewSet):
    queryset = GalleryAlbum.objects.prefetch_related("images").all()
    serializer_class = GalleryAlbumSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description", "location"]
    ordering_fields = ["activity_date", "created_at"]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsAdminLevel()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not (user.is_authenticated and user.is_admin_level):
            qs = qs.filter(is_published=True)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class GalleryImageViewSet(viewsets.ModelViewSet):
    queryset = GalleryImage.objects.select_related("album").all()
    serializer_class = GalleryImageSerializer
    filter_backends = [OrderingFilter]
    ordering_fields = ["sort_order"]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsAdminLevel()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not (user.is_authenticated and user.is_admin_level):
            qs = qs.filter(album__is_published=True)
        album = self.request.query_params.get("album")
        if album:
            qs = qs.filter(album_id=album)
        return qs

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)
