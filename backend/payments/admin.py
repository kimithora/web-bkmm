from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("payment_code", "booking", "amount", "payment_type", "method", "status")
    list_filter = ("status", "method", "payment_type")
    search_fields = ("payment_code", "booking__booking_code")
