"""Serializer galeri (album berisi gambarnya secara read-only)."""

from rest_framework import serializers

from .models import GalleryAlbum, GalleryImage


class GalleryImageSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.CharField(
        source="uploaded_by.username", read_only=True, allow_null=True
    )

    class Meta:
        model = GalleryImage
        fields = ["id", "album", "image", "caption", "sort_order", "uploaded_by", "uploaded_by_username", "created_at"]
        read_only_fields = ["id", "created_at"]


class GalleryAlbumSerializer(serializers.ModelSerializer):
    images = GalleryImageSerializer(many=True, read_only=True)
    booking_code = serializers.CharField(source="booking.booking_code", read_only=True, allow_null=True)
    image_count = serializers.SerializerMethodField()

    class Meta:
        model = GalleryAlbum
        fields = [
            "id", "title", "booking", "booking_code", "description",
            "activity_date", "location", "cover_image", "is_published",
            "created_by", "images", "image_count", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_by", "created_at", "updated_at"]

    def get_image_count(self, obj):
        return obj.images.count()
