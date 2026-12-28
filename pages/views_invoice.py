"""Cetak invoice PDF (WeasyPrint) untuk pesanan/booking.

Berlaku untuk semua transaksi berbasis pesanan (layanan, paket, sewa
inventaris). Peminjaman antar kampus tidak dikenai biaya sehingga tidak
mendapatkan invoice.

Invoice baru bisa diunduh setelah minimal satu pembayaran diverifikasi
oleh staf BKMM. Status pembayaran pada invoice:
- ``DP``       — total terbayar (terverifikasi) belum menutup total harga
- ``PELUNASAN`` — total terbayar sudah menutup seluruh total harga
"""

from decimal import Decimal

from django.contrib import messages
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from bookings.models import Booking
from payments.models import PaymentStatus

from .decorators import login_required_page


def invoice_available(booking):
    """Invoice dapat diunduh setelah ada pembayaran yang diverifikasi staf."""
    return booking.payments.filter(status=PaymentStatus.VERIFIED).exists()


def build_invoice_context(booking):
    """Kumpulkan data lengkap untuk template invoice."""
    payments = list(booking.payments.all())
    verified = [p for p in payments if p.status == PaymentStatus.VERIFIED]
    total_bayar = sum((p.amount for p in verified), Decimal('0'))
    sisa = booking.total_price - total_bayar
    if sisa < 0:
        sisa = Decimal('0')

    profile = getattr(booking.customer, 'profile', None)
    customer = {
        'nama': booking.customer.get_full_name() or booking.customer.username,
        'username': booking.customer.username,
        'email': booking.customer.email or '—',
        'telepon': (profile.phone if profile else '') or '—',
        'kampus': (profile.campus_name if profile else '') or '—',
        'alamat': (profile.address if profile else '') or '—',
    }

    reservations = list(booking.inventory_reservations.all())

    return {
        'booking': booking,
        'customer': customer,
        'items': list(booking.items.all()),
        'reservations': reservations,
        'payments': payments,
        'verified_payments': verified,
        'total_bayar': total_bayar,
        'sisa_bayar': sisa,
        'status_label': 'PELUNASAN' if sisa <= 0 else 'DP',
        'invoice_number': f'INV-{booking.booking_code}',
        'invoice_date': timezone.localtime().strftime('%d/%m/%Y %H:%M'),
    }


@login_required_page
@require_http_methods(['GET'])
def invoice_download(request, pk):
    """Unduh invoice PDF satu pesanan (pemilik pesanan atau staf BKMM)."""
    booking = get_object_or_404(
        Booking.objects.prefetch_related(
            'items', 'payments', 'inventory_reservations__item',
        ),
        pk=pk,
    )

    is_owner = booking.customer_id == request.user.pk
    if not is_owner and not request.user.is_admin_level:
        raise Http404('Pesanan tidak ditemukan.')

    if not invoice_available(booking):
        messages.error(
            request,
            'Invoice dapat diunduh setelah pembayaran diverifikasi oleh staf BKMM.',
        )
        if is_owner:
            return redirect('pages:order_detail', pk=booking.pk)
        return redirect('pages:kelola_bookings')

    context = build_invoice_context(booking)
    html = render_to_string('invoices/invoice.html', context, request=request)

    try:
        from weasyprint import HTML

        pdf = HTML(string=html, base_url=request.build_absolute_uri('/')).write_pdf()
    except OSError:
        # Library sistem (Pango/GTK) belum terpasang di mesin ini.
        messages.error(
            request,
            'Komponen pembuat PDF (WeasyPrint) belum tersedia di server ini.',
        )
        if is_owner:
            return redirect('pages:order_detail', pk=booking.pk)
        return redirect('pages:kelola_bookings')

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="INVOICE-{booking.booking_code}.pdf"'
    )
    return response
