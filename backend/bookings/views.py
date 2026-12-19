"""API booking: client/PIC mengelola booking miliknya, staf mengelola semua."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsAdminLevel

from .models import Booking
from .serializers import (
    BookingSerializer,
    BookingStatusHistorySerializer,
    ChangeBookingStatusSerializer,
)
from .services import change_booking_status


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["booking_code", "event_location"]
    ordering_fields = ["event_start_at", "created_at", "total_price"]

    def get_permissions(self):
        if self.action == "change_status":
            return [IsAdminLevel()]
        return super().get_permissions()

    def get_queryset(self):
        qs = Booking.objects.select_related("customer").prefetch_related("items").all()
        user = self.request.user
        if not user.is_admin_level:
            # Client/PIC hanya melihat booking buatannya sendiri.
            qs = qs.filter(customer=user)
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

    def get_serializer_class(self):
        if self.action == "change_status":
            return ChangeBookingStatusSerializer
        if self.action == "status_history":
            return BookingStatusHistorySerializer
        return BookingSerializer

    def perform_create(self, serializer):
        if self.request.user.is_admin_level:
            serializer.save()  # customer dipilih admin dari payload
        else:
            serializer.save(customer=self.request.user)

    @action(detail=True, methods=["post"], url_path="change-status")
    def change_status(self, request, pk=None):
        booking = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            history = change_booking_status(
                booking,
                serializer.validated_data["status"],
                changed_by=request.user,
                note=serializer.validated_data.get("note", ""),
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            "booking": BookingSerializer(booking).data,
            "history": BookingStatusHistorySerializer(history).data,
        })

    @action(detail=True, methods=["get"], url_path="status-history")
    def status_history(self, request, pk=None):
        booking = self.get_object()
        histories = booking.status_histories.all()
        return Response(BookingStatusHistorySerializer(histories, many=True).data)
