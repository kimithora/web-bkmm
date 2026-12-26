from django.contrib import admin

from .models import CampusLoan, InventoryCategory, InventoryItem, InventoryReservation


@admin.register(InventoryCategory)
class InventoryCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "category", "stock_total", "rental_price_per_day", "condition_status")
    list_filter = ("category", "condition_status", "is_active")
    search_fields = ("sku", "name")


@admin.register(InventoryReservation)
class InventoryReservationAdmin(admin.ModelAdmin):
    list_display = ("item", "booking", "quantity", "reserved_from", "reserved_to", "status")
    list_filter = ("status",)
    search_fields = ("item__name", "booking__booking_code")


@admin.register(CampusLoan)
class CampusLoanAdmin(admin.ModelAdmin):
    list_display = ("loan_code", "borrower_campus", "item", "quantity", "requested_from", "requested_to", "status")
    list_filter = ("status",)
    search_fields = ("loan_code", "borrower_campus", "borrower__username", "item__name")
