"""Serializer paket bundel (items dapat ditulis bersarang)."""

from django.db import transaction
from rest_framework import serializers

from .models import PackageItem, ServicePackage


class PackageItemSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source="service.name", read_only=True)

    class Meta:
        model = PackageItem
        fields = ["id", "service", "service_name", "quantity", "notes"]


class ServicePackageSerializer(serializers.ModelSerializer):
    items = PackageItemSerializer(many=True, required=False)

    class Meta:
        model = ServicePackage
        fields = [
            "id", "name", "description", "price", "duration_minutes",
            "is_active", "items", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        package = ServicePackage.objects.create(**validated_data)
        PackageItem.objects.bulk_create(
            [PackageItem(package=package, **item) for item in items_data]
        )
        return package

    @transaction.atomic
    def update(self, instance, validated_data):
        items_data = validated_data.pop("items", None)
        instance = super().update(instance, validated_data)
        if items_data is not None:
            instance.items.all().delete()
            PackageItem.objects.bulk_create(
                [PackageItem(package=instance, **item) for item in items_data]
            )
        return instance
