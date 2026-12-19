from django.contrib import admin

from .models import PackageItem, ServicePackage


class PackageItemInline(admin.TabularInline):
    model = PackageItem
    extra = 1


@admin.register(ServicePackage)
class ServicePackageAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration_minutes", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    inlines = [PackageItemInline]
