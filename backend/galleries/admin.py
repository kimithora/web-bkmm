from django.contrib import admin

from .models import GalleryAlbum, GalleryImage


class GalleryImageInline(admin.TabularInline):
    model = GalleryImage
    extra = 1


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(admin.ModelAdmin):
    list_display = ("title", "activity_date", "location", "is_published")
    list_filter = ("is_published",)
    search_fields = ("title", "location")
    inlines = [GalleryImageInline]
