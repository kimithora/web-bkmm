"""Serializer booking dengan items bersarang dan aksi ganti status."""

from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from .models import Booking, BookingItem, BookingStatus, BookingStatusHistory


class BookingItemSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source="service.name", read_only=True, allow_null=True)
    package_name = serializers.CharField(source="package.name", read_only=True, allow_null=True)

    class Meta:
        model = BookingItem
        fields = [
            "id", "service", "service_name", "package", "package_name",
            "item_name", "quantity", "unit_price", "subtotal", "notes",
        ]
        read_only_fields = ["id", "subtotal"]
        extra_kwargs = {
            "item_name": {"required": False, "allow_blank": True},
            "unit_price": {"required": False, "allow_null": True},
        }

    def validate(self, attrs):
        service = attrs.get("service")
        package = attrs.get("package")
        # Pada create kedua field datang dari payload; validasi tepat-satu sumber.
        if self.instance is None:
            if bool(service) == bool(package):
                raise serializers.ValidationError(
                    "Item booking harus memilih tepat satu: service atau package."
                )
        else:
            merged_service = attrs.get("service", self.instance.service)
            merged_package = attrs.get("package", self.instance.package)
            if bool(merged_service) == bool(merged_package):
                raise serializers.ValidationError(
                    "Item booking harus memilih tepat satu: service atau package."
                )
        return attrs


class BookingStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_username = serializers.CharField(source="changed_by.username", read_only=True, allow_null=True)

    class Meta:
        model = BookingStatusHistory
        fields = ["id", "status", "note", "changed_by", "changed_by_username", "changed_at"]
        read_only_fields = fields


class BookingSerializer(serializers.ModelSerializer):
    items = BookingItemSerializer(many=True, required=False)
    customer_username = serializers.CharField(source="customer.username", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id", "booking_code", "customer", "customer_username", "status", "status_display",
            "event_start_at", "event_end_at", "event_location", "notes",
            "total_price", "items", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "booking_code", "status", "total_price", "created_at", "updated_at"]
        extra_kwargs = {"customer": {"required": False}}

    def validate_customer(self, value):
        if value.role not in ("client", "pic_kampus"):
            raise serializers.ValidationError("Pemesan harus ber-role client atau PIC kampus.")
        return value

    def validate(self, attrs):
        # Client/PIC tidak mengirim customer: diisi otomatis dari user login.
        # Admin wajib memilihkan customer (client/PIC) saat membuat booking.
        request = self.context.get("request")
        if self.instance is None and request is not None and request.user.is_authenticated:
            if request.user.is_admin_level:
                if not attrs.get("customer"):
                    raise serializers.ValidationError(
                        {"customer": "Admin wajib menentukan pemesan (client/PIC kampus)."}
                    )
            else:
                attrs["customer"] = request.user
        start = attrs.get("event_start_at", getattr(self.instance, "event_start_at", None))
        end = attrs.get("event_end_at", getattr(self.instance, "event_end_at", None))
        if start and end and end <= start:
            raise serializers.ValidationError(
                {"event_end_at": "Waktu selesai harus setelah waktu mulai."}
            )
        return attrs

    @staticmethod
    def _compute_total(items):
        total = Decimal("0")
        for item in items:
            source = item.get("service") or item.get("package")
            unit = item.get("unit_price")
            if unit is None and source is not None:
                unit = source.price
            if unit is not None:
                total += unit * item.get("quantity", 1)
        return total

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        booking = Booking.objects.create(**validated_data)
        for item_data in items_data:
            BookingItem.objects.create(booking=booking, **item_data)
        if items_data:
            booking.total_price = self._compute_total(items_data)
            booking.save(update_fields=["total_price", "updated_at"])
        return booking

    @transaction.atomic
    def update(self, instance, validated_data):
        items_data = validated_data.pop("items", None)
        instance = super().update(instance, validated_data)
        if items_data is not None:
            instance.items.all().delete()
            for item_data in items_data:
                BookingItem.objects.create(booking=instance, **item_data)
            instance.total_price = self._compute_total(items_data)
            instance.save(update_fields=["total_price", "updated_at"])
        return instance


class ChangeBookingStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=BookingStatus.choices)
    note = serializers.CharField(required=False, allow_blank=True, default="")
