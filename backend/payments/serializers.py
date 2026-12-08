"""Serializer pembayaran (status hanya diubah lewat aksi verify/reject)."""

from rest_framework import serializers

from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    booking_code = serializers.CharField(source="booking.booking_code", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    verified_by_username = serializers.CharField(
        source="verified_by.username", read_only=True, allow_null=True
    )

    class Meta:
        model = Payment
        fields = [
            "id", "booking", "booking_code", "payment_code", "amount",
            "payment_type", "method", "status", "status_display", "proof_image",
            "paid_at", "verified_by", "verified_by_username", "verified_at",
            "notes", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "payment_code", "status", "verified_by", "verified_at",
            "created_at", "updated_at",
        ]

    def validate_booking(self, value):
        request = self.context.get("request")
        if request is not None and not request.user.is_admin_level and value.customer_id != request.user.pk:
            raise serializers.ValidationError("Anda hanya dapat membayar booking milik sendiri.")
        return value
