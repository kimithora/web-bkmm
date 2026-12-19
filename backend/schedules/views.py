"""API jadwal: staf menulis; pengguna lain hanya melihat yang terkait booking-nya."""

from django.db.models import Q
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated, SAFE_METHODS

from accounts.permissions import IsAdminLevel

from .models import ArtistGroup, GroupMember, Schedule
from .serializers import ArtistGroupSerializer, GroupMemberSerializer, ScheduleSerializer


class ArtistGroupViewSet(viewsets.ModelViewSet):
    queryset = ArtistGroup.objects.select_related("leader").all()
    serializer_class = ArtistGroupSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["name", "description"]
    ordering_fields = ["name", "created_at"]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]
        return [IsAdminLevel()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if self.request.method in SAFE_METHODS and user.is_authenticated and user.is_admin_level:
            return qs
        if self.request.method in SAFE_METHODS:
            return qs.filter(is_active=True)
        return qs


class GroupMemberViewSet(viewsets.ModelViewSet):
    queryset = GroupMember.objects.select_related("group", "user").all()
    serializer_class = GroupMemberSerializer
    filter_backends = [SearchFilter]
    search_fields = ["user__username", "group__name"]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAdminLevel()]

    def get_queryset(self):
        qs = super().get_queryset()
        group = self.request.query_params.get("group")
        if group:
            qs = qs.filter(group_id=group)
        return qs


class ScheduleViewSet(viewsets.ModelViewSet):
    queryset = Schedule.objects.select_related("group", "booking").all()
    serializer_class = ScheduleSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "location"]
    ordering_fields = ["start_at", "created_at"]

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAdminLevel()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_admin_level:
            # Client/PIC hanya melihat jadwal yang terkait booking miliknya.
            qs = qs.filter(Q(booking__customer=user) | Q(group__members__user=user)).distinct()
        booking = self.request.query_params.get("booking")
        if booking:
            qs = qs.filter(booking_id=booking)
        group = self.request.query_params.get("group")
        if group:
            qs = qs.filter(group_id=group)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
