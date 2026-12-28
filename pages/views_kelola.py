"""Panel kelola staf: dashboard + pengelolaan data operasional BKMM."""

from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db.models import Avg, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from django.views.decorators.http import require_http_methods

from accounts.models import Role, User
from accounts.serializers import AdminUserCreateSerializer
from bookings.models import Booking, BookingStatus, Review, ReviewSentiment, STATUS_TRANSITIONS
from bookings.services import change_booking_status
from galleries.models import GalleryAlbum, GalleryImage
from inventory.models import CampusLoan, CampusLoanStatus, InventoryCategory, InventoryItem, ItemCondition
from packages.models import ServicePackage
from payments.models import Payment, PaymentStatus
from reports.models import Report, ReportType
from schedules.models import ArtistGroup, Schedule, ScheduleStatus
from services.models import Service, ServiceCategory

from .decorators import staff_required_page


def _aware(value):
    """String datetime-local -> datetime aware (atau None)."""
    from django.utils import timezone as tz

    parsed = parse_datetime(value or '')
    if parsed is None:
        return None
    if tz.is_naive(parsed):
        parsed = tz.make_aware(parsed, tz.get_current_timezone())
    return parsed


def _money(value):
    """String rupiah ('1.500.000', '1500000') -> Decimal atau None."""
    if not value:
        return None
    try:
        return Decimal(str(value).replace('.', '').replace(',', '').strip())
    except (InvalidOperation, ValueError):
        return None


# --------------------------------------------------------------------- #
# Dashboard
# --------------------------------------------------------------------- #

@staff_required_page
def dashboard(request):
    bookings = Booking.objects.all()
    payments = Payment.objects.all()

    today = timezone.now()
    recent_bookings = bookings.select_related('customer')[:8]
    pending_payments = (
        payments.filter(status=PaymentStatus.PENDING)
        .select_related('booking__customer')[:8]
    )

    context = {
        'page_title': 'Dashboard',
        'page_subtitle': 'Ringkasan operasional BKMM secara langsung dari database.',
        'stats': [
            {'icon': 'bi-cart-check', 'label': 'Total pesanan',
             'value': bookings.count(), 'hint': 'semua waktu'},
            {'icon': 'bi-hourglass-split', 'label': 'Menunggu konfirmasi',
             'value': bookings.filter(status=BookingStatus.PENDING).count(),
             'hint': 'perlu tindakan staf'},
            {'icon': 'bi-credit-card', 'label': 'Pembayaran pending',
             'value': payments.filter(status=PaymentStatus.PENDING).count(),
             'hint': 'menunggu verifikasi'},
            {'icon': 'bi-people', 'label': 'Pengguna terdaftar',
             'value': User.objects.filter(is_active=True).count(),
             'hint': 'akun aktif'},
            {'icon': 'bi-journal-text', 'label': 'Layanan aktif',
             'value': Service.objects.filter(is_active=True).count(),
             'hint': 'di katalog'},
            {'icon': 'bi-cash-stack', 'label': 'Pendapatan terverifikasi',
             'value': payments.filter(status=PaymentStatus.VERIFIED)
                              .aggregate(total=Sum('amount'))['total'] or 0,
             'hint': 'total nominal'},
            {'icon': 'bi-calendar3', 'label': 'Jadwal terjadwal',
             'value': Schedule.objects.filter(status=ScheduleStatus.SCHEDULED).count(),
             'hint': 'belum selesai'},
            {'icon': 'bi-images', 'label': 'Album galeri',
             'value': GalleryAlbum.objects.filter(is_published=True).count(),
             'hint': 'sudah terbit'},
        ],
        'recent_bookings': recent_bookings,
        'pending_payments': pending_payments,
        'now': today,
    }
    return render(request, 'kelola/dashboard.html', context)


# --------------------------------------------------------------------- #
# Layanan
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def services(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'delete':
            service = get_object_or_404(Service, pk=request.POST.get('pk'))
            name = service.name
            try:
                service.delete()
                messages.success(request, f'Layanan "{name}" dihapus.')
            except Exception:  # noqa: BLE001 — masih dipakai pesanan (PROTECT)
                messages.error(request, f'Layanan "{name}" tidak dapat dihapus karena sudah dipakai pesanan.')
            return redirect('pages:kelola_services')

        if action == 'toggle':
            service = get_object_or_404(Service, pk=request.POST.get('pk'))
            service.is_active = not service.is_active
            service.save(update_fields=['is_active', 'updated_at'])
            state = 'diaktifkan' if service.is_active else 'dinonaktifkan'
            messages.success(request, f'Layanan "{service.name}" {state}.')
            return redirect('pages:kelola_services')

        category_id = request.POST.get('category')
        category = get_object_or_404(ServiceCategory, pk=category_id) if category_id else None
        name = request.POST.get('name', '').strip()
        price = _money(request.POST.get('price'))

        if category is None:
            messages.error(request, 'Kategori wajib dipilih.')
        elif not name:
            messages.error(request, 'Nama layanan wajib diisi.')
        elif price is None or price < 0:
            messages.error(request, 'Harga tidak valid.')
        else:
            defaults = {
                'category': category,
                'name': name,
                'description': request.POST.get('description', '').strip(),
                'price': price,
                'duration_minutes': request.POST.get('duration_minutes') or None,
                'is_active': request.POST.get('is_active') == 'on',
            }
            pk = request.POST.get('pk')
            if pk and Service.objects.filter(pk=pk).exists():
                service = Service.objects.filter(pk=pk).first()
                for field, value in defaults.items():
                    setattr(service, field, value)
                service.save()
                messages.success(request, f'Layanan "{service.name}" diperbarui.')
            else:
                service = Service.objects.create(**defaults)
                messages.success(request, f'Layanan "{service.name}" ditambahkan.')
            return redirect('pages:kelola_services')

    query = request.GET.get('q', '').strip()
    services_qs = Service.objects.select_related('category')
    if query:
        services_qs = services_qs.filter(
            Q(name__icontains=query) | Q(category__name__icontains=query)
        )

    edit_id = request.GET.get('edit')
    editing = Service.objects.filter(pk=edit_id).first() if edit_id else None

    return render(request, 'kelola/services.html', {
        'page_title': 'Kelola Layanan',
        'page_subtitle': 'Tambah, ubah, dan atur visibilitas layanan di katalog.',
        'services': services_qs,
        'categories': ServiceCategory.objects.all(),
        'query': query,
        'editing': editing,
    })


# --------------------------------------------------------------------- #
# Paket
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def packages(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'delete':
            package = get_object_or_404(ServicePackage, pk=request.POST.get('pk'))
            name = package.name
            try:
                package.delete()
                messages.success(request, f'Paket "{name}" dihapus.')
            except Exception:  # noqa: BLE001
                messages.error(request, f'Paket "{name}" tidak dapat dihapus karena sudah dipakai pesanan.')
            return redirect('pages:kelola_packages')

        if action == 'toggle':
            package = get_object_or_404(ServicePackage, pk=request.POST.get('pk'))
            package.is_active = not package.is_active
            package.save(update_fields=['is_active', 'updated_at'])
            state = 'diaktifkan' if package.is_active else 'dinonaktifkan'
            messages.success(request, f'Paket "{package.name}" {state}.')
            return redirect('pages:kelola_packages')

        name = request.POST.get('name', '').strip()
        price = _money(request.POST.get('price'))

        if not name:
            messages.error(request, 'Nama paket wajib diisi.')
        elif price is None or price < 0:
            messages.error(request, 'Harga tidak valid.')
        else:
            defaults = {
                'description': request.POST.get('description', '').strip(),
                'price': price,
                'duration_minutes': request.POST.get('duration_minutes') or None,
                'is_active': request.POST.get('is_active') == 'on',
            }
            pk = request.POST.get('pk')
            if pk and ServicePackage.objects.filter(pk=pk).exists():
                package = ServicePackage.objects.filter(pk=pk).first()
                package.name = name
                for field, value in defaults.items():
                    setattr(package, field, value)
                package.save()
                messages.success(request, f'Paket "{package.name}" diperbarui.')
            else:
                package = ServicePackage.objects.create(name=name, **defaults)
                messages.success(request, f'Paket "{package.name}" ditambahkan.')
            return redirect('pages:kelola_packages')

    query = request.GET.get('q', '').strip()
    packages_qs = ServicePackage.objects.prefetch_related('items__service')
    if query:
        packages_qs = packages_qs.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    edit_id = request.GET.get('edit')
    editing = ServicePackage.objects.filter(pk=edit_id).first() if edit_id else None

    return render(request, 'kelola/packages.html', {
        'page_title': 'Kelola Paket',
        'page_subtitle': 'Susun paket bundel layanan beserta harganya.',
        'packages': packages_qs,
        'query': query,
        'editing': editing,
    })


# --------------------------------------------------------------------- #
# Pesanan (booking)
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def bookings(request):
    if request.method == 'POST':
        booking = get_object_or_404(
            Booking.objects.select_related('customer'), pk=request.POST.get('pk')
        )
        new_status = request.POST.get('status', '')
        if new_status not in BookingStatus.values:
            messages.error(request, 'Status pesanan tidak valid.')
        elif new_status not in STATUS_TRANSITIONS[BookingStatus(booking.status)]:
            messages.error(
                request,
                f'Perpindahan dari "{booking.get_status_display()}" ke '
                f'"{dict(BookingStatus.choices).get(new_status, new_status)}" tidak diizinkan.',
            )
        else:
            try:
                change_booking_status(
                    booking, new_status, changed_by=request.user,
                    note=request.POST.get('note', '').strip(),
                )
                messages.success(
                    request,
                    f'Pesanan {booking.booking_code} menjadi '
                    f'"{booking.get_status_display()}".',
                )
            except ValueError as exc:
                messages.error(request, str(exc))
        return redirect('pages:kelola_bookings')

    status_filter = request.GET.get('status', '')
    query = request.GET.get('q', '').strip()

    bookings_qs = Booking.objects.select_related('customer').prefetch_related(
        'items', 'inventory_reservations__item'
    )
    if status_filter:
        bookings_qs = bookings_qs.filter(status=status_filter)
    if query:
        bookings_qs = bookings_qs.filter(
            Q(booking_code__icontains=query)
            | Q(customer__username__icontains=query)
            | Q(customer__first_name__icontains=query)
            | Q(event_location__icontains=query)
        )

    detail_id = request.GET.get('detail')
    detail = None
    detail_has_verified_payment = False
    if detail_id:
        detail = (
            Booking.objects.filter(pk=detail_id)
            .select_related('customer')
            .prefetch_related(
                'items', 'payments', 'status_histories__changed_by',
                'inventory_reservations__item',
            )
            .first()
        )
        if detail is not None:
            detail_has_verified_payment = detail.payments.filter(
                status=PaymentStatus.VERIFIED,
            ).exists()

    bookings_list = list(bookings_qs[:100])
    for booking in bookings_list:
        # Status berikutnya yang sah menurut tabel transisi.
        booking.allowed_next = [
            (value, label) for value, label in BookingStatus.choices
            if value in STATUS_TRANSITIONS[BookingStatus(booking.status)]
        ]

    return render(request, 'kelola/bookings.html', {
        'page_title': 'Kelola Pesanan',
        'page_subtitle': 'Konfirmasi, selesaikan, atau batalkan pesanan pelanggan.',
        'bookings': bookings_list,
        'status_filter': status_filter,
        'status_choices': BookingStatus.choices,
        'query': query,
        'detail': detail,
        'detail_has_verified_payment': detail_has_verified_payment,
        'total': bookings_qs.count(),
    })


# --------------------------------------------------------------------- #
# Jadwal
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def schedules(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'status':
            schedule = get_object_or_404(Schedule, pk=request.POST.get('pk'))
            new_status = request.POST.get('status', '')
            if new_status not in ScheduleStatus.values:
                messages.error(request, 'Status jadwal tidak valid.')
            else:
                schedule.status = new_status
                schedule.save(update_fields=['status', 'updated_at'])
                messages.success(
                    request,
                    f'Jadwal "{schedule.title}" menjadi "{schedule.get_status_display()}".',
                )
            return redirect('pages:kelola_schedules')

        if action == 'delete':
            schedule = get_object_or_404(Schedule, pk=request.POST.get('pk'))
            title = schedule.title
            schedule.delete()
            messages.success(request, f'Jadwal "{title}" dihapus.')
            return redirect('pages:kelola_schedules')

        group_id = request.POST.get('group')
        group = get_object_or_404(ArtistGroup, pk=group_id) if group_id else None
        title = request.POST.get('title', '').strip()
        start_at = _aware(request.POST.get('start_at'))
        end_at = _aware(request.POST.get('end_at'))
        location = request.POST.get('location', '').strip()

        if group is None:
            messages.error(request, 'Grup seniman wajib dipilih.')
        elif not title:
            messages.error(request, 'Judul jadwal wajib diisi.')
        elif start_at is None:
            messages.error(request, 'Waktu mulai wajib diisi.')
        elif end_at is None:
            messages.error(request, 'Waktu selesai wajib diisi.')
        elif end_at <= start_at:
            messages.error(request, 'Waktu selesai harus setelah waktu mulai.')
        elif not location:
            messages.error(request, 'Lokasi wajib diisi.')
        else:
            schedule = Schedule.objects.create(
                group=group,
                title=title,
                start_at=start_at,
                end_at=end_at,
                location=location,
                status=request.POST.get('status', ScheduleStatus.SCHEDULED),
                notes=request.POST.get('notes', '').strip(),
                created_by=request.user,
            )
            messages.success(request, f'Jadwal "{schedule.title}" berhasil dibuat.')
            return redirect('pages:kelola_schedules')

    status_filter = request.GET.get('status', '')
    schedules_qs = Schedule.objects.select_related('group', 'booking', 'created_by')
    if status_filter:
        schedules_qs = schedules_qs.filter(status=status_filter)

    edit_id = request.GET.get('edit')
    editing = Schedule.objects.filter(pk=edit_id).first() if edit_id else None

    return render(request, 'kelola/schedules.html', {
        'page_title': 'Kelola Jadwal',
        'page_subtitle': 'Atur jadwal kegiatan grup seniman dan pemakaian panggung.',
        'schedules': schedules_qs[:100],
        'groups': ArtistGroup.objects.all(),
        'status_filter': status_filter,
        'status_choices': ScheduleStatus.choices,
        'editing': editing,
    })


# --------------------------------------------------------------------- #
# Inventaris
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def inventory(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'delete':
            item = get_object_or_404(InventoryItem, pk=request.POST.get('pk'))
            name = item.name
            try:
                item.delete()
                messages.success(request, f'Barang "{name}" dihapus.')
            except Exception:  # noqa: BLE001 — PROTECT dari reservasi
                messages.error(request, f'Barang "{name}" masih direferensikan reservasi dan tidak dapat dihapus.')
            return redirect('pages:kelola_inventory')

        if action == 'toggle':
            item = get_object_or_404(InventoryItem, pk=request.POST.get('pk'))
            item.is_active = not item.is_active
            item.save(update_fields=['is_active', 'updated_at'])
            state = 'diaktifkan' if item.is_active else 'dinonaktifkan'
            messages.success(request, f'Barang "{item.name}" {state}.')
            return redirect('pages:kelola_inventory')

        if action == 'category':
            name = request.POST.get('name', '').strip()
            if not name:
                messages.error(request, 'Nama kategori wajib diisi.')
            elif InventoryCategory.objects.filter(name__iexact=name).exists():
                messages.error(request, 'Kategori tersebut sudah ada.')
            else:
                InventoryCategory.objects.create(name=name)
                messages.success(request, f'Kategori "{name}" ditambahkan.')
            return redirect('pages:kelola_inventory')

        category_id = request.POST.get('category')
        category = get_object_or_404(InventoryCategory, pk=category_id) if category_id else None
        sku = request.POST.get('sku', '').strip()
        name = request.POST.get('name', '').strip()
        price = _money(request.POST.get('rental_price_per_day'))
        image = request.FILES.get('image')

        if category is None:
            messages.error(request, 'Kategori wajib dipilih.')
        elif not sku or not name:
            messages.error(request, 'SKU dan nama barang wajib diisi.')
        elif price is None or price < 0:
            messages.error(request, 'Harga sewa tidak valid.')
        else:
            defaults = {
                'category': category,
                'name': name,
                'description': request.POST.get('description', '').strip(),
                'stock_total': request.POST.get('stock_total') or 0,
                'rental_price_per_day': price,
                'condition_status': request.POST.get(
                    'condition_status', ItemCondition.BAIK
                ),
                'is_active': request.POST.get('is_active') == 'on',
            }
            if image is not None:
                defaults['image'] = image
            pk = request.POST.get('pk')
            if pk and InventoryItem.objects.filter(pk=pk).exists():
                item = InventoryItem.objects.filter(pk=pk).first()
                for field, value in defaults.items():
                    setattr(item, field, value)
                item.save()
                messages.success(request, f'Barang "{item.name}" diperbarui.')
            else:
                if InventoryItem.objects.filter(sku__iexact=sku).exists():
                    messages.error(request, f'SKU "{sku}" sudah dipakai barang lain.')
                    return redirect('pages:kelola_inventory')
                item = InventoryItem.objects.create(sku=sku, **defaults)
                messages.success(request, f'Barang "{item.name}" ditambahkan.')
            return redirect('pages:kelola_inventory')

    query = request.GET.get('q', '').strip()
    items = InventoryItem.objects.select_related('category')
    if query:
        items = items.filter(
            Q(name__icontains=query) | Q(sku__icontains=query)
            | Q(category__name__icontains=query)
        )

    edit_id = request.GET.get('edit')
    editing = InventoryItem.objects.filter(pk=edit_id).first() if edit_id else None

    return render(request, 'kelola/inventory.html', {
        'page_title': 'Kelola Inventaris',
        'page_subtitle': 'Data perlengkapan, stok, kondisi, dan harga sewa harian.',
        'items': items,
        'categories': InventoryCategory.objects.all(),
        'conditions': ItemCondition.choices,
        'query': query,
        'editing': editing,
        'low_stock': items.filter(stock_total__lte=2),
    })


# --------------------------------------------------------------------- #
# Pembayaran
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def payments(request):
    if request.method == 'POST':
        payment = get_object_or_404(
            Payment.objects.select_related('booking'), pk=request.POST.get('pk')
        )
        action = request.POST.get('action', '')

        if action not in ('verify', 'reject'):
            messages.error(request, 'Aksi pembayaran tidak valid.')
        elif payment.status != PaymentStatus.PENDING:
            messages.error(request, 'Hanya pembayaran berstatus menunggu yang bisa diproses.')
        elif action == 'verify':
            payment.status = PaymentStatus.VERIFIED
            payment.verified_by = request.user
            payment.verified_at = timezone.now()
            payment.save(update_fields=[
                'status', 'verified_by', 'verified_at', 'updated_at',
            ])
            messages.success(
                request,
                f'Pembayaran {payment.payment_code} berhasil diverifikasi.',
            )
        else:
            payment.status = PaymentStatus.REJECTED
            payment.verified_by = request.user
            payment.verified_at = timezone.now()
            payment.notes = (payment.notes + '\n' if payment.notes else '') + (
                request.POST.get('reason', '').strip() or 'Ditolak oleh staf.'
            )
            payment.save(update_fields=[
                'status', 'verified_by', 'verified_at', 'notes', 'updated_at',
            ])
            messages.info(request, f'Pembayaran {payment.payment_code} ditolak.')
        return redirect('pages:kelola_payments')

    status_filter = request.GET.get('status', '')
    payments_qs = Payment.objects.select_related('booking__customer', 'verified_by')
    if status_filter:
        payments_qs = payments_qs.filter(status=status_filter)

    detail_id = request.GET.get('detail')
    detail = None
    if detail_id:
        detail = Payment.objects.filter(pk=detail_id).select_related(
            'booking__customer', 'verified_by'
        ).first()

    return render(request, 'kelola/payments.html', {
        'page_title': 'Kelola Pembayaran',
        'page_subtitle': 'Verifikasi bukti transfer, tunai, QRIS, dan e-wallet.',
        'payments': payments_qs[:100],
        'status_filter': status_filter,
        'status_choices': PaymentStatus.choices,
        'detail': detail,
        'total_pending': Payment.objects.filter(status=PaymentStatus.PENDING).count(),
        'total_verified': (
            Payment.objects.filter(status=PaymentStatus.VERIFIED)
            .aggregate(total=Sum('amount'))['total'] or 0
        ),
    })


# --------------------------------------------------------------------- #
# Galeri
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def galleries(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'delete':
            album = get_object_or_404(GalleryAlbum, pk=request.POST.get('pk'))
            title = album.title
            album.delete()
            messages.success(request, f'Album "{title}" dihapus.')
            return redirect('pages:kelola_galleries')

        if action == 'toggle':
            album = get_object_or_404(GalleryAlbum, pk=request.POST.get('pk'))
            album.is_published = not album.is_published
            album.save(update_fields=['is_published', 'updated_at'])
            state = 'diterbitkan' if album.is_published else 'diarsipkan'
            messages.success(request, f'Album "{album.title}" {state}.')
            return redirect('pages:kelola_galleries')

        if action == 'image':
            album = get_object_or_404(GalleryAlbum, pk=request.POST.get('album_pk'))
            image = request.FILES.get('image')
            if image is None:
                messages.error(request, 'File gambar wajib dipilih.')
            else:
                GalleryImage.objects.create(
                    album=album,
                    image=image,
                    caption=request.POST.get('caption', '').strip(),
                    uploaded_by=request.user,
                )
                messages.success(request, f'Gambar ditambahkan ke album "{album.title}".')
            return redirect('pages:kelola_galleries')

        title = request.POST.get('title', '').strip()
        if not title:
            messages.error(request, 'Judul album wajib diisi.')
        else:
            album = GalleryAlbum.objects.create(
                title=title,
                description=request.POST.get('description', '').strip(),
                activity_date=request.POST.get('activity_date') or None,
                location=request.POST.get('location', '').strip(),
                is_published=request.POST.get('is_published') == 'on',
                created_by=request.user,
            )
            cover = request.FILES.get('cover_image')
            if cover:
                album.cover_image = cover
                album.save(update_fields=['cover_image'])
            messages.success(request, f'Album "{album.title}" dibuat.')
            return redirect('pages:kelola_galleries')

    query = request.GET.get('q', '').strip()
    albums = GalleryAlbum.objects.prefetch_related('images').select_related('booking')
    if query:
        albums = albums.filter(
            Q(title__icontains=query) | Q(location__icontains=query)
        )

    return render(request, 'kelola/galleries.html', {
        'page_title': 'Kelola Galeri',
        'page_subtitle': 'Album kegiatan beserta foto-foto pendukungnya.',
        'albums': albums[:60],
        'query': query,
        'total_images': GalleryImage.objects.count(),
    })


# --------------------------------------------------------------------- #
# Laporan
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def reports(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'delete':
            report = get_object_or_404(Report, pk=request.POST.get('pk'))
            title = report.title
            report.delete()
            messages.success(request, f'Laporan "{title}" dihapus.')
            return redirect('pages:kelola_reports')

        title = request.POST.get('title', '').strip()
        report_type = request.POST.get('report_type', ReportType.PENDAPATAN)
        period_end = parse_date(request.POST.get('period_end') or '')
        period_start = parse_date(request.POST.get('period_start') or '')

        if not title:
            messages.error(request, 'Judul laporan wajib diisi.')
        elif period_end is None:
            messages.error(request, 'Tanggal periode selesai wajib diisi.')
        elif period_start and period_end and period_start > period_end:
            messages.error(request, 'Periode mulai tidak boleh setelah periode selesai.')
        elif report_type not in ReportType.values:
            messages.error(request, 'Jenis laporan tidak valid.')
        else:
            Report.objects.create(
                generated_by=request.user,
                title=title,
                report_type=report_type,
                period_start=period_start,
                period_end=period_end,
                summary=request.POST.get('summary', '').strip(),
            )
            messages.success(request, f'Laporan "{title}" tersimpan.')
            return redirect('pages:kelola_reports')

    type_filter = request.GET.get('type', '')
    reports_qs = Report.objects.select_related('generated_by')
    if type_filter:
        reports_qs = reports_qs.filter(report_type=type_filter)

    # Angka ringkas live dari database (bukan sekadar arsip laporan).
    payments = Payment.objects.filter(status=PaymentStatus.VERIFIED)
    bookings = Booking.objects.all()
    summary_stats = [
        {'label': 'Pendapatan terverifikasi',
         'value': payments.aggregate(total=Sum('amount'))['total'] or 0, 'money': True},
        {'label': 'Pesanan selesai',
         'value': bookings.filter(status=BookingStatus.COMPLETED).count(), 'money': False},
        {'label': 'Pesanan berjalan',
         'value': bookings.filter(status__in=[
             BookingStatus.PENDING, BookingStatus.CONFIRMED,
         ]).count(), 'money': False},
        {'label': 'Pembayaran menunggu',
         'value': Payment.objects.filter(status=PaymentStatus.PENDING).count(),
         'money': False},
    ]

    return render(request, 'kelola/reports.html', {
        'page_title': 'Laporan',
        'page_subtitle': 'Arsip laporan operasional dan ringkasan angka terkini.',
        'reports': reports_qs[:60],
        'type_filter': type_filter,
        'type_choices': ReportType.choices,
        'summary_stats': summary_stats,
    })


# --------------------------------------------------------------------- #
# Pengguna
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def users(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'toggle':
            target = get_object_or_404(User, pk=request.POST.get('pk'))
            if target == request.user:
                messages.error(request, 'Anda tidak dapat menonaktifkan akun sendiri.')
            else:
                target.is_active = not target.is_active
                target.save(update_fields=['is_active'])
                state = 'diaktifkan' if target.is_active else 'dinonaktifkan'
                messages.success(request, f'Akun "{target.username}" {state}.')
            return redirect('pages:kelola_users')

        if action == 'setujui':
            target = get_object_or_404(User, pk=request.POST.get('pk'))
            if target.role != Role.PIC_KAMPUS:
                messages.error(request, 'Hanya akun PIC kampus yang dapat disetujui.')
            elif target.is_active:
                messages.error(request, 'Akun tersebut sudah aktif.')
            else:
                profile = target.profile
                profile.is_approved = True
                profile.save(update_fields=['is_approved'])
                target.is_active = True
                target.save(update_fields=['is_active'])
                messages.success(
                    request,
                    f'Akun PIC kampus "{target.username}" disetujui dan sekarang aktif.',
                )
            return redirect('pages:kelola_users')

        if action == 'role':
            if request.user.role != Role.SUPERADMIN:
                messages.error(request, 'Hanya superadmin yang boleh mengubah role.')
                return redirect('pages:kelola_users')
            target = get_object_or_404(User, pk=request.POST.get('pk'))
            new_role = request.POST.get('role', '')
            if new_role not in Role.values:
                messages.error(request, 'Role tidak valid.')
            elif target == request.user:
                messages.error(request, 'Anda tidak dapat mengubah role akun sendiri.')
            else:
                target.role = new_role
                target.save(update_fields=['role'])
                messages.success(
                    request,
                    f'Role "{target.username}" menjadi "{target.get_role_display()}".',
                )
            return redirect('pages:kelola_users')

        # Pembuatan user baru (superadmin saja).
        if request.user.role != Role.SUPERADMIN:
            messages.error(request, 'Hanya superadmin yang dapat membuat pengguna baru.')
            return redirect('pages:kelola_users')

        # Gabungkan POST dan berkas undangan (FILES) agar FileField
        # (mis. rekomendasi_pdf) terbaca oleh serializer.
        data = dict(request.POST)
        for key, uploaded in request.FILES.items():
            data[key] = uploaded
        serializer = AdminUserCreateSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()
            messages.success(
                request,
                f'Pengguna "{user.username}" ({user.get_role_display()}) berhasil dibuat.',
            )
            return redirect('pages:kelola_users')
        for _field, errors in serializer.errors.items():
            for error in errors:
                messages.error(request, error)
        return redirect('pages:kelola_users')

    query = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', '')
    users_qs = User.objects.select_related('profile').order_by('-date_joined')
    if query:
        users_qs = users_qs.filter(
            Q(username__icontains=query)
            | Q(email__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
        )
    if role_filter:
        users_qs = users_qs.filter(role=role_filter)

    return render(request, 'kelola/users.html', {
        'page_title': 'Kelola Pengguna',
        'page_subtitle': 'Daftar akun, role, dan status aktif pengguna sistem.',
        'users': users_qs[:100],
        'query': query,
        'role_filter': role_filter,
        'role_choices': Role.choices,
        'is_superadmin': request.user.role == Role.SUPERADMIN,
        'form_errors': {},
    })

# --------------------------------------------------------------------- #
# Peminjaman antar kampus
# --------------------------------------------------------------------- #

@staff_required_page
@require_http_methods(['GET', 'POST'])
def campus_loans(request):
    if request.method == 'POST':
        loan = get_object_or_404(CampusLoan.objects.select_related('item', 'borrower'), pk=request.POST.get('pk'))
        action = request.POST.get('action', '')
        note = request.POST.get('admin_note', '').strip()

        allowed = {
            'approve': (CampusLoanStatus.PENDING, CampusLoanStatus.APPROVED, 'disetujui'),
            'reject': (CampusLoanStatus.PENDING, CampusLoanStatus.REJECTED, 'ditolak'),
            'borrowed': (CampusLoanStatus.APPROVED, CampusLoanStatus.BORROWED, 'ditandai sedang dipinjam'),
            'returned': (CampusLoanStatus.BORROWED, CampusLoanStatus.RETURNED, 'ditandai dikembalikan'),
            'cancel': (CampusLoanStatus.PENDING, CampusLoanStatus.CANCELLED, 'dibatalkan'),
        }

        if action not in allowed:
            messages.error(request, 'Aksi peminjaman tidak valid.')
            return redirect('pages:kelola_campus_loans')

        required_status, new_status, label = allowed[action]
        if loan.status != required_status:
            messages.error(request, f'Status peminjaman tidak memungkinkan aksi ini.')
            return redirect('pages:kelola_campus_loans')

        # Penyesuaian stok: berkurang saat disetujui, kembali saat dikembalikan.
        if action == 'approve':
            if loan.item.stock_total < loan.quantity:
                messages.error(request, f'Stok {loan.item.name} tidak mencukupi (tersisa {loan.item.stock_total}).')
                return redirect('pages:kelola_campus_loans')
            loan.item.stock_total = loan.item.stock_total - loan.quantity
            loan.item.save(update_fields=['stock_total', 'updated_at'])
            loan.approved_by = request.user

        loan.status = new_status
        if note:
            loan.admin_note = note
        if action == 'returned':
            loan.actual_returned_at = timezone.now()
            loan.item.stock_total = loan.item.stock_total + loan.quantity
            loan.item.save(update_fields=['stock_total', 'updated_at'])

        loan.save()
        messages.success(request, f'Peminjaman {loan.loan_code} {label}.')
        return redirect('pages:kelola_campus_loans')

    status_filter = request.GET.get('status', '')
    query = request.GET.get('q', '').strip()
    loans = CampusLoan.objects.select_related('item', 'borrower', 'approved_by')
    if status_filter:
        loans = loans.filter(status=status_filter)
    if query:
        loans = loans.filter(
            Q(loan_code__icontains=query)
            | Q(borrower_campus__icontains=query)
            | Q(borrower__username__icontains=query)
            | Q(item__name__icontains=query)
        )

    return render(request, 'kelola/campus_loans.html', {
        'page_title': 'Peminjaman Antar Kampus',
        'page_subtitle': 'Kelola pengajuan peminjaman perlengkapan oleh PIC kampus.',
        'loans': loans[:100],
        'status_filter': status_filter,
        'status_choices': CampusLoanStatus.choices,
        'query': query,
    })


@staff_required_page
@require_http_methods(['GET'])
def reviews(request):
    """Ulasan pelanggan + hasil analisis sentimen (panel staf BKMM)."""
    sentiment_filter = request.GET.get('sentiment', '')
    query = request.GET.get('q', '').strip()

    reviews_qs = Review.objects.select_related(
        'booking', 'booking__customer',
    )
    if sentiment_filter in ReviewSentiment.values:
        reviews_qs = reviews_qs.filter(sentiment=sentiment_filter)
    if query:
        reviews_qs = reviews_qs.filter(
            Q(comment__icontains=query)
            | Q(booking__booking_code__icontains=query)
            | Q(booking__customer__username__icontains=query)
            | Q(booking__customer__first_name__icontains=query)
        )

    # Statistik keseluruhan (tanpa filter) untuk kartu ringkasan.
    avg_score = Review.objects.aggregate(avg=Avg('score'))['avg']
    avg_rating = Review.objects.aggregate(avg=Avg('rating'))['avg']
    stats = {
        'total': Review.objects.count(),
        'positive': Review.objects.filter(sentiment=ReviewSentiment.POSITIVE).count(),
        'negative': Review.objects.filter(sentiment=ReviewSentiment.NEGATIVE).count(),
        'neutral': Review.objects.filter(sentiment=ReviewSentiment.NEUTRAL).count(),
        'avg_score': round(avg_score, 2) if avg_score is not None else 0.0,
        'avg_rating': round(avg_rating, 2) if avg_rating is not None else None,
    }

    # Pesanan selesai yang pelanggannya belum mengisi ulasan.
    pending_reviews = Booking.objects.filter(
        status=BookingStatus.COMPLETED, review__isnull=True,
    ).select_related('customer').order_by('-updated_at')[:20]

    return render(request, 'kelola/reviews.html', {
        'page_title': 'Ulasan & Sentimen',
        'page_subtitle': 'Analisis sentimen ulasan pelanggan (NLP leksikon).',
        'reviews': reviews_qs[:100],
        'stats': stats,
        'pending_reviews': pending_reviews,
        'sentiment_filter': sentiment_filter,
        'sentiment_choices': ReviewSentiment.choices,
        'query': query,
    })
