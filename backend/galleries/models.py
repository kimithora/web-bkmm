"""Album dan gambar galeri kegiatan BKMM."""

from django.conf import settings
from django.db import models


class GalleryAlbum(models.Model):
    title = models.CharField("judul album", max_length=200)
    booking = models.ForeignKey(
        "bookings.Booking",
        on_delete=models.SET_NULL,
        related_name="gallery_albums",
        null=True,
        blank=True,
        help_text="Opsional: album kegiatan yang berasal dari sebuah booking.",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="gallery_albums",
        null=True,
        blank=True,
    )
    description = models.TextField("deskripsi", blank=True)
    activity_date = models.DateField("tanggal kegiatan", null=True, blank=True)
    location = models.CharField("lokasi", max_length=255, blank=True)
    cover_image = models.ImageField("sampul", upload_to="galleries/covers/", null=True, blank=True)
    is_published = models.BooleanField("terbit", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-activity_date", "-created_at"]

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    album = models.ForeignKey(GalleryAlbum, on_delete=models.CASCADE, related_name="images")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="gallery_images",
        null=True,
        blank=True,
    )
    image = models.ImageField("gambar", upload_to="galleries/images/")
    caption = models.CharField("keterangan", max_length=255, blank=True)
    sort_order = models.PositiveIntegerField("urutan", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"Gambar {self.album.title} #{self.sort_order}"
