"""Routing URL API untuk aplikasi galleries."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import GalleryAlbumViewSet, GalleryImageViewSet

router = DefaultRouter()
router.register("albums", GalleryAlbumViewSet, basename="gallery-album")
router.register("images", GalleryImageViewSet, basename="gallery-image")

urlpatterns = [path("", include(router.urls))]
