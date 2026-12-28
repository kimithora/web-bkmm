"""Halaman pelanggan: katalog, pemesanan, daftar/detail pesanan, profil."""

from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime, parse_date
from django.views.decorators.http import require_http_methods

from accounts.serializers import ChangePasswordSerializer, UpdateMeSerializer
from bookings.models import Booking, BookingItem, BookingStatus, BookingStatusHistory, Review
from bookings.services import change_booking_status
from bookings.sentiment import analyze as analyze_sentiment, label_id
from galleries.models import GalleryAlbum, GalleryImage
from inventory.models import CampusLoan, CampusLoanStatus, InventoryCategory, InventoryItem, InventoryReservation, ReservationStatus
from inventory.services import available_stock, available_stock_for_loan, estimate_rental_total
from packages.models import ServicePackage
from payments.models import Payment, PaymentMethod, PaymentStatus, PaymentType
from services.models import Service, ServiceCategory

from .decorators import customer_page, login_required_page, pic_kampus_page


def _aware(value):
    """String datetime dari <input type=datetime-local> -> datetime aware."""
    parsed = parse_datetime(value or '')
    if parsed is None:
        return None
    if timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed, timezone.get_current_timezone())
    return parsed


# --------------------------------------------------------------------- #
# Katalog
# --------------------------------------------------------------------- #

def catalog(request):
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')

    services = Service.objects.filter(is_active=True).select_related('category')
    if query:
        services = services.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )
    if category_id:
        services = services.filter(category_id=category_id)

    packages = ServicePackage.objects.filter(is_active=True)
    if query:
        packages = packages.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    inventory_items = InventoryItem.objects.filter(is_active=True).select_related('category')
    if query:
        inventory_items = inventory_items.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(sku__icontains=query)
            | Q(category__name__icontains=query)
        )

    return render(request, 'customer/catalog.html', {
        'page_title': 'Katalog Layanan',
        'page_subtitle': 'Pilih layanan atau paket yang ingin Anda pesan.',
        'services': services,
        'packages': packages,
        'inventory_items': inventory_items,
        'categories': ServiceCategory.objects.all(),
        'query': query,
        'active_category': category_id,
    })


# --------------------------------------------------------------------- #
# Pemesanan
# --------------------------------------------------------------------- #

@customer_page
@require_http_methods(['GET', 'POST'])
def booking_create(request):
    services = Service.objects.filter(is_active=True).select_related('category')
    packages = ServicePackage.objects.filter(is_active=True)
    inventory_items = InventoryItem.objects.filter(is_active=True).select_related('category')

    if request.method == 'POST':
        source_type = request.POST.get('source_type', 'service')
        if source_type not in ('service', 'package', 'inventory'):
            source_type = 'service'
        source_id = request.POST.get('source_id', '')
        quantity_raw = request.POST.get('quantity', '1')
        start_raw = request.POST.get('event_start_at', '')
        end_raw = request.POST.get('event_end_at', '')
        location = request.POST.get('event_location', '').strip()
        notes = request.POST.get('notes', '').strip()

        errors = []

        source = None
        if source_type == 'package':
            source = packages.filter(pk=source_id).first() if source_id else None
            source_label = 'paket'
        elif source_type == 'inventory':
            source = inventory_items.filter(pk=source_id).first() if source_id else None
            source_label = 'produk'
        else:
            source = services.filter(pk=source_id).first() if source_id else None
            source_label = 'layanan'
        if source is None:
            errors.append(f'Pilih {source_label} yang ingin dipesan.')

        try:
            quantity = max(1, int(quantity_raw or 1))
        except ValueError:
            quantity = 1
            errors.append('Jumlah harus berupa angka.')

        start_at = _aware(start_raw)
        if start_at is None:
            errors.append('Tanggal & waktu mulai acara wajib diisi.')

        end_at = _aware(end_raw) if end_raw else None
        if end_raw and end_at is None:
            errors.append('Format waktu selesai tidak valid.')
        if start_at and end_at and end_at <= start_at:
            errors.append('Waktu selesai harus setelah waktu mulai.')
        if source_type == 'inventory' and end_at is None:
            errors.append('Tanggal selesai sewa wajib diisi untuk produk/perlengkapan.')

        if not location:
            errors.append('Lokasi acara wajib diisi.')

        if source_type == 'inventory' and source is not None and start_at and end_at:
            if quantity > source.stock_total:
                errors.append(f'Stok {source.name} hanya tersedia {source.stock_total}.')
            else:
                sisa = available_stock(source, start_at.date(), end_at.date())
                if quantity > sisa:
                    errors.append(
                        f'Stok {source.name} pada tanggal tersebut hanya tersedia {sisa}.'
                    )

        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            with transaction.atomic():
                booking = Booking.objects.create(
                    customer=request.user,
                    status=BookingStatus.PENDING,
                    event_start_at=start_at,
                    event_end_at=end_at,
                    event_location=location,
                    notes=notes,
                )
                if source_type == 'inventory':
                    reserved_from = start_at.date()
                    reserved_to = end_at.date()
                    total = estimate_rental_total(
                        source, quantity, reserved_from, reserved_to
                    )
                    InventoryReservation.objects.create(
                        booking=booking,
                        item=source,
                        quantity=quantity,
                        unit_price_per_day=source.rental_price_per_day,
                        reserved_from=reserved_from,
                        reserved_to=reserved_to,
                        status=ReservationStatus.RESERVED,
                        notes=notes,
                    )
                    # Kurangi stok saat sewa/reservasi dibuat.
                    source.stock_total = max(source.stock_total - quantity, 0)
                    source.save(update_fields=['stock_total', 'updated_at'])
                    booking.total_price = total
                    booking.save(update_fields=['total_price', 'updated_at'])
                else:
                    item = BookingItem.objects.create(
                        booking=booking,
                        service=source if source_type == 'service' else None,
                        package=source if source_type == 'package' else None,
                        quantity=quantity,
                    )
                    booking.total_price = item.subtotal
                    booking.save(update_fields=['total_price', 'updated_at'])
                BookingStatusHistory.objects.create(
                    booking=booking,
                    status=BookingStatus.PENDING,
                    note='Pesanan dibuat oleh pelanggan.',
                    changed_by=request.user,
                )
            messages.success(
                request,
                f'Pesanan {booking.booking_code} berhasil dikirim. '
                'Menunggu konfirmasi dari BKMM.',
            )
            return redirect('pages:order_detail', pk=booking.pk)

    # Prefill dari tautan "Pesan"/"Sewa" pada katalog.
    prefill = request.POST.get('source_id') or request.GET.get('service') or ''
    prefill_type = 'service'
    if request.POST.get('source_type') in ('service', 'package', 'inventory'):
        prefill_type = request.POST.get('source_type')
    elif request.GET.get('package'):
        prefill_type = 'package'
        prefill = request.GET.get('package')
    elif request.GET.get('item'):
        prefill_type = 'inventory'
        prefill = request.GET.get('item')

    return render(request, 'customer/booking.html', {
        'page_title': 'Formulir Pemesanan',
        'page_subtitle': 'Isi data berikut untuk mengajukan pesanan layanan.',
        'services': services,
        'packages': packages,
        'inventory_items': inventory_items,
        'prefill': prefill,
        'prefill_type': prefill_type,
        'source_type': prefill_type,
        'source_id': prefill,
        'form_values': request.POST,
    })


# --------------------------------------------------------------------- #
# Pesanan saya
# --------------------------------------------------------------------- #

@customer_page
@require_http_methods(['GET'])
def order_list(request):
    bookings = Booking.objects.filter(customer=request.user).prefetch_related(
        'items', 'inventory_reservations__item'
    )
    status_filter = request.GET.get('status', '')
    if status_filter:
        bookings = bookings.filter(status=status_filter)

    return render(request, 'customer/orders.html', {
        'page_title': 'Pesanan Saya',
        'page_subtitle': 'Pantau status pesanan dan pembayaran Anda.',
        'bookings': bookings,
        'status_filter': status_filter,
        'status_choices': BookingStatus.choices,
    })


@customer_page
@require_http_methods(['GET', 'POST'])
def order_detail(request, pk):
    booking = get_object_or_404(
        Booking.objects.prefetch_related(
            'items', 'payments', 'status_histories', 'inventory_reservations__item'
        ),
        pk=pk,
        customer=request.user,
    )

    if request.method == 'POST':
        amount_raw = request.POST.get('amount', '').strip()
        payment_type = request.POST.get('payment_type', PaymentType.DP)
        method = request.POST.get('method', PaymentMethod.TRANSFER)
        proof = request.FILES.get('proof_image')
        notes = request.POST.get('notes', '').strip()

        try:
            amount = Decimal(amount_raw.replace(',', ''))
            if amount <= 0:
                raise InvalidOperation
        except (InvalidOperation, AttributeError):
            messages.error(request, 'Jumlah pembayaran harus lebih dari 0.')
            return redirect('pages:order_detail', pk=booking.pk)

        if payment_type not in PaymentType.values:
            messages.error(request, 'Jenis pembayaran tidak valid.')
            return redirect('pages:order_detail', pk=booking.pk)
        if method not in PaymentMethod.values:
            messages.error(request, 'Metode pembayaran tidak valid.')
            return redirect('pages:order_detail', pk=booking.pk)
        if proof is None:
            messages.error(request, 'Bukti pembayaran wajib diunggah.')
            return redirect('pages:order_detail', pk=booking.pk)

        Payment.objects.create(
            booking=booking,
            amount=amount,
            payment_type=payment_type,
            method=method,
            proof_image=proof,
            paid_at=timezone.now(),
            notes=notes,
        )
        messages.success(
            request,
            'Bukti pembayaran terkirim. Menunggu verifikasi dari BKMM.',
        )
        return redirect('pages:order_detail', pk=booking.pk)

    return render(request, 'customer/order_detail.html', {
        'page_title': f'Pesanan {booking.booking_code}',
        'page_subtitle': booking.get_status_display(),
        'booking': booking,
        'inventory_reservations': booking.inventory_reservations.all(),
        'payments': booking.payments.all(),
        'history': booking.status_histories.select_related('changed_by'),
        'payment_types': PaymentType.choices,
        'payment_methods': PaymentMethod.choices,
        'has_verified_payment': booking.payments.filter(
            status=PaymentStatus.VERIFIED,
        ).exists(),
        'sisa_bayar': booking.total_price - sum(
            (p.amount for p in booking.payments.all() if p.status == 'verified'),
            Decimal('0'),
        ),
        'review': Review.objects.filter(booking=booking).first(),
    })


@login_required_page
@require_http_methods(['POST'])
def review_submit(request, pk):
    """Kirim atau ubah ulasan pesanan yang sudah selesai.

    Sentimen dihitung ulang setiap kali ulasan disimpan.
    """
    booking = get_object_or_404(Booking, pk=pk, customer=request.user)
    if booking.status != BookingStatus.COMPLETED:
        messages.error(request, 'Ulasan hanya bisa diberikan setelah pesanan selesai.')
        return redirect('pages:order_detail', pk=pk)

    comment = request.POST.get('comment', '').strip()
    if len(comment) < 5:
        messages.error(request, 'Tulis ulasan minimal 5 karakter.')
        return redirect('pages:order_detail', pk=pk)

    try:
        rating = int(request.POST.get('rating', ''))
    except (TypeError, ValueError):
        rating = 0
    if rating not in (1, 2, 3, 4, 5):
        messages.error(request, 'Pilih rating bintang 1–5.')
        return redirect('pages:order_detail', pk=pk)

    label, score = analyze_sentiment(comment)
    Review.objects.update_or_create(
        booking=booking,
        defaults={
            'comment': comment,
            'rating': rating,
            'sentiment': label,
            'score': score,
        },
    )
    messages.success(
        request,
        f'Ulasan tersimpan. Sentimen terdeteksi: {label_id(label)}.',
    )
    return redirect('pages:order_detail', pk=pk)


# --------------------------------------------------------------------- #
# Profil
# --------------------------------------------------------------------- #

@login_required_page
@require_http_methods(['GET', 'POST'])
def profile(request):
    user = request.user

    if request.method == 'POST':
        action = request.POST.get('action', 'profile')

        if action == 'password':
            serializer = ChangePasswordSerializer(
                data=request.POST, context={'request': request}
            )
            if serializer.is_valid():
                user.set_password(serializer.validated_data['new_password'])
                user.save()
                messages.success(request, 'Password berhasil diubah.')
                return redirect('pages:profile')
            for _field, errors in serializer.errors.items():
                for error in errors:
                    messages.error(request, error)
            return redirect('pages:profile')

        # Perbarui profil (email, nama, telepon, alamat, kampus).
        data = {
            'email': request.POST.get('email', ''),
            'first_name': request.POST.get('first_name', ''),
            'last_name': request.POST.get('last_name', ''),
            'phone': request.POST.get('phone', ''),
            'address': request.POST.get('address', ''),
            'campus_name': request.POST.get('campus_name', ''),
            'birth_date': request.POST.get('birth_date') or None,
        }
        serializer = UpdateMeSerializer(
            data=data, instance=user, context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            messages.success(request, 'Profil berhasil diperbarui.')
            return redirect('pages:profile')
        for _field, errors in serializer.errors.items():
            for error in errors:
                messages.error(request, error)
        return redirect('pages:profile')

    return render(request, 'customer/profile.html', {
        'page_title': 'Profil Saya',
        'page_subtitle': 'Kelola data akun dan password Anda.',
        'profile_obj': user.profile,
        'birth_date_value': (
            user.profile.birth_date.isoformat() if user.profile.birth_date else ''
        ),
    })


# --------------------------------------------------------------------- #
# Galeri (eksplorasi foto kegiatan bagi semua pengguna terautentikasi)
# --------------------------------------------------------------------- #

@login_required_page
@require_http_methods(['GET'])
def galeri(request):
    """Daftar album kegiatan yang telah dipublikasikan, dapat dieksplorasi semua role."""
    query = request.GET.get('q', '').strip()
    albums = (
        GalleryAlbum.objects.filter(is_published=True)
        .prefetch_related('images')
        .order_by('-activity_date', '-created_at')
    )
    if query:
        albums = albums.filter(Q(title__icontains=query) | Q(location__icontains=query))

    return render(request, 'customer/galeri.html', {
        'page_title': 'Galeri Kegiatan',
        'page_subtitle': 'Telusuri foto-foto kegiatan BKMM yang telah dipublikasikan.',
        'albums': albums[:60],
        'query': query,
    })


@login_required_page
@require_http_methods(['GET'])
def galeri_detail(request, pk):
    """Lihat seluruh foto yang diunggah dalam satu album tertentu."""
    album = get_object_or_404(
        GalleryAlbum.objects.prefetch_related('images'), pk=pk, is_published=True
    )
    return render(request, 'customer/galeri_detail.html', {
        'page_title': album.title,
        'page_subtitle': 'Koleksi foto dalam album ini.',
        'album': album,
    })

# --------------------------------------------------------------------- #
# Peminjaman antar kampus
# --------------------------------------------------------------------- #

@pic_kampus_page
@require_http_methods(['GET', 'POST'])
def campus_loans(request):
    # Tampilkan barang milik kampus lain (antar kampus). Barang BKMM (tanpa owner) tidak masuk sini.
    items = (
        InventoryItem.objects.filter(is_active=True, owner__isnull=False)
        .exclude(owner=request.user)
        .select_related('category', 'owner__profile')
        .order_by('owner_campus', 'name')
    )
    profile = getattr(request.user, 'profile', None)
    default_campus = (profile.campus_name if profile and profile.campus_name else '')

    if request.method == 'POST':
        item_id = request.POST.get('item')
        quantity_raw = request.POST.get('quantity', '1')
        start_raw = request.POST.get('requested_from', '')
        end_raw = request.POST.get('requested_to', '')
        purpose = request.POST.get('purpose', '').strip()
        borrower_campus = request.POST.get('borrower_campus', '').strip() or default_campus

        errors = []
        item = items.filter(pk=item_id).first() if item_id else None
        if item is None:
            errors.append('Pilih barang yang ingin dipinjam.')
        try:
            quantity = max(1, int(quantity_raw or 1))
        except ValueError:
            quantity = 1
            errors.append('Jumlah harus berupa angka.')
        requested_from = parse_date(start_raw) if start_raw else None
        requested_to = parse_date(end_raw) if end_raw else None
        if requested_from is None:
            errors.append('Tanggal pinjam wajib diisi.')
        if requested_to is None:
            errors.append('Tanggal kembali wajib diisi.')
        if requested_from and requested_to and requested_to < requested_from:
            errors.append('Tanggal kembali tidak boleh sebelum tanggal pinjam.')
        if not borrower_campus:
            errors.append('Nama kampus peminjam wajib diisi.')
        if not purpose:
            errors.append('Keperluan peminjaman wajib diisi.')

        if item and requested_from and requested_to and requested_to >= requested_from:
            if quantity > item.stock_total:
                errors.append(f'Stok {item.name} hanya {item.stock_total}.')
            else:
                sisa = available_stock_for_loan(item, requested_from, requested_to)
                if quantity > sisa:
                    errors.append(f'Stok {item.name} pada rentang tanggal tersebut hanya tersedia {sisa}.')

        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            CampusLoan.objects.create(
                borrower=request.user,
                borrower_campus=borrower_campus,
                item=item,
                quantity=quantity,
                requested_from=requested_from,
                requested_to=requested_to,
                purpose=purpose,
                request_letter=request.FILES.get('request_letter'),
                status=CampusLoanStatus.PENDING,
            )
            messages.success(request, 'Pengajuan peminjaman antar kampus berhasil dikirim. Menunggu persetujuan staf BKMM.')
            return redirect('pages:campus_loans')

    loans = CampusLoan.objects.filter(borrower=request.user).select_related('item', 'approved_by', 'item__owner')
    status_filter = request.GET.get('status', '')
    if status_filter:
        loans = loans.filter(status=status_filter)

    # Riwayat barang milik kampus ini yang dipinjam kampus lain
    incoming_loans = (
        CampusLoan.objects.filter(item__owner=request.user)
        .select_related('item', 'borrower', 'borrower__profile', 'approved_by')
        .order_by('-created_at')
    )

    return render(request, 'customer/campus_loans.html', {
        'page_title': 'Peminjaman Antar Kampus',
        'page_subtitle': 'Ajukan dan pantau peminjaman perlengkapan untuk kebutuhan kampus Anda.',
        'loans': loans,
        'incoming_loans': incoming_loans,
        'items': items,
        'status_filter': status_filter,
        'status_choices': CampusLoanStatus.choices,
        'default_campus': default_campus,
        'form_values': request.POST,
    })


@pic_kampus_page
@require_http_methods(['POST'])
def campus_loan_cancel(request, pk):
    loan = get_object_or_404(CampusLoan, pk=pk, borrower=request.user)
    if loan.status != CampusLoanStatus.PENDING:
        messages.error(request, 'Hanya pengajuan berstatus menunggu yang dapat dibatalkan.')
    else:
        loan.status = CampusLoanStatus.CANCELLED
        loan.save(update_fields=['status', 'updated_at'])
        messages.success(request, f'Pengajuan {loan.loan_code} dibatalkan.')
    return redirect('pages:campus_loans')

# --------------------------------------------------------------------- #
# Inventaris kampus (milik PIC kampus)
# --------------------------------------------------------------------- #

@customer_page
@require_http_methods(['GET', 'POST'])
def campus_inventory(request):
    if not request.user.is_pic_kampus:
        messages.error(request, 'Halaman inventaris kampus hanya untuk akun PIC Kampus.')
        return redirect('pages:profile')

    profile = getattr(request.user, 'profile', None)
    campus_name = (profile.campus_name if profile and profile.campus_name else '').strip()

    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'delete':
            item = get_object_or_404(InventoryItem, pk=request.POST.get('pk'), owner=request.user)
            name = item.name
            try:
                item.delete()
                messages.success(request, f'Barang "{name}" dihapus.')
            except Exception:
                messages.error(request, f'Barang "{name}" tidak dapat dihapus karena sudah dipakai data lain.')
            return redirect('pages:campus_inventory')

        if action == 'toggle':
            item = get_object_or_404(InventoryItem, pk=request.POST.get('pk'), owner=request.user)
            item.is_active = not item.is_active
            item.save(update_fields=['is_active', 'updated_at'])
            messages.success(request, f'Barang "{item.name}" {"diaktifkan" if item.is_active else "dinonaktifkan"}.')
            return redirect('pages:campus_inventory')

        name = request.POST.get('name', '').strip()
        sku = request.POST.get('sku', '').strip()
        category_id = request.POST.get('category')
        description = request.POST.get('description', '').strip()
        stock_raw = request.POST.get('stock_total', '0')
        condition = request.POST.get('condition_status', 'baik')
        image = request.FILES.get('image')
        category = InventoryCategory.objects.filter(pk=category_id).first() if category_id else None

        errors = []
        if not name:
            errors.append('Nama barang wajib diisi.')
        if not sku:
            errors.append('SKU/kode barang wajib diisi.')
        if category is None:
            errors.append('Kategori wajib dipilih.')
        try:
            stock_total = max(0, int(stock_raw or 0))
        except ValueError:
            stock_total = 0
            errors.append('Stok harus berupa angka.')
        if condition not in ('baik', 'rusak', 'maintenance'):
            condition = 'baik'

        pk = request.POST.get('pk')
        if pk:
            item = InventoryItem.objects.filter(pk=pk, owner=request.user).first()
            if item is None:
                errors.append('Barang tidak ditemukan.')
        else:
            item = None
            if sku and InventoryItem.objects.filter(sku__iexact=sku).exists():
                errors.append(f'SKU "{sku}" sudah dipakai.')

        if errors:
            for e in errors:
                messages.error(request, e)
        else:
            if item:
                item.category = category
                item.name = name
                item.sku = sku
                item.description = description
                item.stock_total = stock_total
                item.condition_status = condition
                item.owner_campus = campus_name
                if image:
                    item.image = image
                item.save()
                messages.success(request, f'Barang "{item.name}" diperbarui.')
            else:
                InventoryItem.objects.create(
                    owner=request.user,
                    owner_campus=campus_name,
                    category=category,
                    name=name,
                    sku=sku,
                    description=description,
                    stock_total=stock_total,
                    rental_price_per_day=0,
                    condition_status=condition,
                    image=image,
                    is_active=True,
                )
                messages.success(request, f'Barang "{name}" ditambahkan ke inventaris kampus.')
            return redirect('pages:campus_inventory')

    query = request.GET.get('q', '').strip()
    items = InventoryItem.objects.filter(owner=request.user).select_related('category')
    if query:
        items = items.filter(Q(name__icontains=query) | Q(sku__icontains=query))
    edit_id = request.GET.get('edit')
    editing = items.filter(pk=edit_id).first() if edit_id else None

    return render(request, 'customer/campus_inventory.html', {
        'page_title': 'Inventaris Kampus Saya',
        'page_subtitle': 'Kelola daftar perlengkapan milik kampus Anda agar bisa dipinjam kampus lain.',
        'items': items,
        'categories': InventoryCategory.objects.all(),
        'conditions': [('baik', 'Baik'), ('rusak', 'Rusak'), ('maintenance', 'Maintenance')],
        'editing': editing,
        'query': query,
        'campus_name': campus_name,
    })
