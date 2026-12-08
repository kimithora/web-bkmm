from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Role, User, UserProfile


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "email", "role", "is_staff", "is_active", "date_joined")
    list_filter = ("role", "is_staff", "is_superuser", "is_active")
    search_fields = ("username", "email", "first_name", "last_name")
    ordering = ("username",)

    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Role WEB-BKMM", {"fields": ("role",)}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Role WEB-BKMM", {"fields": ("role",)}),
    )

    def get_readonly_fields(self, request, obj=None):
        # Superadmin pertama (role superadmin) tidak dapat diubah role-nya dari admin GUI.
        readonly = list(super().get_readonly_fields(request, obj))
        if obj is not None and obj.role == Role.SUPERADMIN and not request.user.is_superuser:
            readonly.append("role")
        return readonly


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "campus_name")
    search_fields = ("user__username", "phone", "campus_name")
