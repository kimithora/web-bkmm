"""Serializer inventaris dan reservasi."""

from rest_framework import serializers

from .models import InventoryCategory, InventoryItem, InventoryReservation


class InventoryCategorySerializer(serializers.ModelSerializer):
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = InventoryCategory
        fields = ["id", "name", "description", "item_count", "created_at"]
        read_only_fields = ["id", "created_at"]

    def get_item_count(self, obj):
        return obj.items.filter(is_active=True).count()


class InventoryItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = InventoryItem
        fields = [
            "id", "category", "category_name", "sku", "name", "description",
            "stock_total", "rental_price_per_day", "condition_status",
            "image", "is_active", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class InventoryReservationSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source="item.name", read_only=True)
    booking_code = serializers.CharField(source="booking.booking_code", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = InventoryReservation
        fields = [
            "id", "booking", "booking_code", "item", "item_name", "quantity",
            "unit_price_per_day", "reserved_from", "reserved_to", "returned_at",
            "status", "status_display", "notes", "created_at",
        ]
        read_only_fields = ["id", "created_at", "unit_price_per_day"]
        extra_kwargs = {
            "status": {"required": False},
            "unit_price_per_day": {"required": False},
        }

    def validate_booking(self, value):
        request = self.context.get("request")
        if request is not None and not request.user.is_admin_level and value.customer_id != request.user.pk:
            raise serializers.ValidationError("Anda hanya dapat membuat reservasi untuk booking milik sendiri.")
        return value

    def validate(self, attrs):
        start = attrs.get("reserved_from", getattr(self.instance, "reserved_from", None))
        end = attrs.get("reserved_to", getattr(self.instance, "reserved_to", None))
        if start and end and end < start:
            raise serializers.ValidationError({"reserved_to": "Tanggal selesai tidak boleh sebelum tanggal mulai."})
        return attrs
