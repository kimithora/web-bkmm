from django.contrib import admin

from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("title", "report_type", "period_end", "generated_by", "generated_at")
    list_filter = ("report_type",)
    search_fields = ("title", "summary")
