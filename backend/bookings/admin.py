from django.contrib import admin

from .models import Booking, BookingItem, BookingStatusHistory


class BookingItemInline(admin.TabularInline):
    model = BookingItem
    extra = 0


class BookingStatusHistoryInline(admin.TabularInline):
    model = BookingStatusHistory
    extra = 0
    readonly_fields = ("status", "changed_by", "note", "changed_at")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("booking_code", "customer", "status", "event_start_at", "total_price")
    list_filter = ("status",)
    search_fields = ("booking_code", "customer__username", "event_location")
    inlines = [BookingItemInline, BookingStatusHistoryInline]
