"""Signal aplikasi accounts: profil dibuat otomatis untuk setiap user baru."""

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User, UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    UserProfile.objects.get_or_create(user=instance)
