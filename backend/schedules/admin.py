from django.contrib import admin

from .models import ArtistGroup, GroupMember, Schedule


class GroupMemberInline(admin.TabularInline):
    model = GroupMember
    extra = 1


@admin.register(ArtistGroup)
class ArtistGroupAdmin(admin.ModelAdmin):
    list_display = ("name", "group_type", "leader", "is_active")
    list_filter = ("group_type", "is_active")
    search_fields = ("name",)
    inlines = [GroupMemberInline]


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("title", "group", "booking", "start_at", "status")
    list_filter = ("status", "group")
    search_fields = ("title", "location")
