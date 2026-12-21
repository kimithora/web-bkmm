"""Business logic untuk aplikasi inventory."""

from decimal import Decimal

from django.db.models import Sum

from .models import InventoryReservation, ReservationStatus


ACTIVE_RESERVATION_STATUSES = (
    ReservationStatus.RESERVED,
    ReservationStatus.IN_USE,
)


def rental_days(start_date, end_date):
    """Jumlah hari sewa (inklusif tanggal mulai dan selesai)."""
    return (end_date - start_date).days + 1


def reserved_quantity(item, start_date, end_date, exclude_booking_id=None):
    """Total stok item yang sudah direservasi pada rentang tanggal tertentu."""
    qs = InventoryReservation.objects.filter(
        item=item,
        status__in=ACTIVE_RESERVATION_STATUSES,
        reserved_from__lte=end_date,
        reserved_to__gte=start_date,
    )
    if exclude_booking_id is not None:
        qs = qs.exclude(booking_id=exclude_booking_id)
    return qs.aggregate(total=Sum("quantity"))["total"] or 0


def available_stock(item, start_date, end_date, exclude_booking_id=None):
    """Sisa stok item yang dapat disewa pada rentang tanggal tertentu."""
    reserved = reserved_quantity(item, start_date, end_date, exclude_booking_id)
    return max(item.stock_total - reserved, 0)


def estimate_rental_total(item, quantity, start_date, end_date):
    """Perkiraan total biaya sewa: harga/hari x jumlah x lama hari."""
    days = rental_days(start_date, end_date)
    return Decimal(item.rental_price_per_day) * quantity * days
