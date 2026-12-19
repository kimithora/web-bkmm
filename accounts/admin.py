from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import EmailOTPChallenge, Role, SecurityAuditLog, User, UserProfile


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


@admin.register(EmailOTPChallenge)
class EmailOTPChallengeAdmin(admin.ModelAdmin):
    # Digest OTP/token sengaja tidak ditampilkan di admin.
    list_display = ("user", "purpose", "attempts", "expires_at", "consumed_at", "created_at")
    list_filter = ("purpose",)
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "purpose", "attempts", "expires_at", "consumed_at", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(SecurityAuditLog)
class SecurityAuditLogAdmin(admin.ModelAdmin):
    list_display = ("event_type", "user", "email", "ip_address", "created_at")
    list_filter = ("event_type",)
    search_fields = ("email", "user__username")
    readonly_fields = ("user", "event_type", "email", "ip_address", "user_agent", "metadata", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
