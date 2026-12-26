"""Business logic booking: total harga dan perubahan status."""

from decimal import Decimal

from django.db import transaction
from django.db.models import Sum

from .models import BookingStatus, BookingStatusHistory, STATUS_TRANSITIONS


def recalculate_total(booking):
    total = booking.items.aggregate(total=Sum("subtotal"))["total"] or Decimal("0")
    if booking.total_price != total:
        booking.total_price = total
        booking.save(update_fields=["total_price", "updated_at"])
    return total


@transaction.atomic
def change_booking_status(booking, new_status, changed_by=None, note=""):
    """Ubah status booking sesuai STATUS_TRANSITIONS + catat riwayat.

    Melempar ValueError bila transisi tidak sah.
    """
    new_status = BookingStatus(new_status)
    allowed = STATUS_TRANSITIONS.get(BookingStatus(booking.status), set())
    if new_status not in allowed:
        current = BookingStatus(booking.status).label
        raise ValueError(
            f"Booking berstatus '{current}' tidak dapat diubah ke '{new_status.label}'."
        )
    booking.status = new_status
    booking.save(update_fields=["status", "updated_at"])
    if new_status in (BookingStatus.CANCELLED, BookingStatus.COMPLETED):
        from inventory.models import InventoryReservation, ReservationStatus

        active_reservations = list(
            InventoryReservation.objects.filter(
                booking=booking,
                status__in=[ReservationStatus.RESERVED, ReservationStatus.IN_USE],
            ).select_related('item')
        )
        for reservation in active_reservations:
            item = reservation.item
            item.stock_total = item.stock_total + reservation.quantity
            item.save(update_fields=['stock_total', 'updated_at'])
            if new_status == BookingStatus.CANCELLED:
                reservation.status = ReservationStatus.CANCELLED
                reservation.save(update_fields=['status'])
            else:
                from django.utils import timezone

                reservation.status = ReservationStatus.RETURNED
                reservation.returned_at = reservation.returned_at or timezone.now()
                reservation.save(update_fields=['status', 'returned_at'])
    return BookingStatusHistory.objects.create(
        booking=booking, changed_by=changed_by, status=new_status, note=note
    )
