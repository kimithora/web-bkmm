"""Business logic pembayaran: verifikasi oleh admin BKMM/superadmin."""

from django.db import transaction
from django.utils import timezone

from .models import PaymentStatus


@transaction.atomic
def verify_payment(payment, verifier, approve=True):
    """Tandai pembayaran verified/rejected. ValueError bila sudah diproses."""
    if payment.status != PaymentStatus.PENDING:
        raise ValueError(f"Pembayaran sudah berstatus '{payment.get_status_display()}'.")
    payment.status = PaymentStatus.VERIFIED if approve else PaymentStatus.REJECTED
    payment.verified_by = verifier
    payment.verified_at = timezone.now()
    payment.save(update_fields=["status", "verified_by", "verified_at", "updated_at"])
    return payment
