"""Serializer laporan operasional (khusus staf)."""

from rest_framework import serializers

from .models import Report


class ReportSerializer(serializers.ModelSerializer):
    generated_by_username = serializers.CharField(
        source="generated_by.username", read_only=True, allow_null=True
    )
    report_type_display = serializers.CharField(source="get_report_type_display", read_only=True)

    class Meta:
        model = Report
        fields = [
            "id", "title", "report_type", "report_type_display",
            "period_start", "period_end", "file", "summary",
            "generated_by", "generated_by_username", "generated_at",
        ]
        read_only_fields = ["id", "generated_by", "generated_at"]

    def validate(self, attrs):
        start = attrs.get("period_start", getattr(self.instance, "period_start", None))
        end = attrs.get("period_end", getattr(self.instance, "period_end", None))
        if start and end and end < start:
            raise serializers.ValidationError({"period_end": "Tanggal periode selesai tidak boleh sebelum mulai."})
        return attrs
