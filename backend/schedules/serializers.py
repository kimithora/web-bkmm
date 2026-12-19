"""Serializer grup seniman dan jadwal."""

from rest_framework import serializers

from .models import ArtistGroup, GroupMember, Schedule


class ArtistGroupSerializer(serializers.ModelSerializer):
    leader_username = serializers.CharField(source="leader.username", read_only=True, allow_null=True)
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = ArtistGroup
        fields = [
            "id", "name", "group_type", "leader", "leader_username",
            "description", "is_active", "member_count", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_member_count(self, obj):
        return obj.members.filter(is_active=True).count()


class GroupMemberSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    group_name = serializers.CharField(source="group.name", read_only=True)

    class Meta:
        model = GroupMember
        fields = ["id", "group", "group_name", "user", "username", "role_in_group", "joined_at", "is_active"]


class ScheduleSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source="group.name", read_only=True)
    booking_code = serializers.CharField(source="booking.booking_code", read_only=True, allow_null=True)

    class Meta:
        model = Schedule
        fields = [
            "id", "group", "group_name", "booking", "booking_code", "created_by",
            "title", "start_at", "end_at", "location", "status", "notes",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs):
        start = attrs.get("start_at", getattr(self.instance, "start_at", None))
        end = attrs.get("end_at", getattr(self.instance, "end_at", None))
        if start and end and end <= start:
            raise serializers.ValidationError({"end_at": "Waktu selesai harus setelah waktu mulai."})
        return attrs
