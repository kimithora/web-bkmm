from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import inventory.models


class Migration(migrations.Migration):

    dependencies = [
        ('inventory', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='CampusLoan',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('loan_code', models.CharField(blank=True, max_length=20, unique=True, verbose_name='kode peminjaman')),
                ('borrower_campus', models.CharField(max_length=150, verbose_name='kampus peminjam')),
                ('quantity', models.PositiveIntegerField(default=1, verbose_name='jumlah')),
                ('requested_from', models.DateField(verbose_name='tanggal pinjam')),
                ('requested_to', models.DateField(verbose_name='tanggal kembali')),
                ('purpose', models.TextField(verbose_name='keperluan')),
                ('status', models.CharField(choices=[('pending', 'Menunggu persetujuan'), ('approved', 'Disetujui'), ('rejected', 'Ditolak'), ('borrowed', 'Sedang dipinjam'), ('returned', 'Dikembalikan'), ('cancelled', 'Dibatalkan')], default='pending', max_length=20, verbose_name='status')),
                ('admin_note', models.TextField(blank=True, verbose_name='catatan admin')),
                ('actual_returned_at', models.DateTimeField(blank=True, null=True, verbose_name='dikembalikan pada')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('approved_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='approved_campus_loans', to=settings.AUTH_USER_MODEL, verbose_name='disetujui oleh')),
                ('borrower', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='campus_loans', to=settings.AUTH_USER_MODEL, verbose_name='pemohon')),
                ('item', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='campus_loans', to='inventory.inventoryitem', verbose_name='barang')),
            ],
            options={
                'verbose_name': 'peminjaman antar kampus',
                'verbose_name_plural': 'peminjaman antar kampus',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='campusloan',
            constraint=models.CheckConstraint(condition=models.Q(('quantity__gte', 1)), name='campus_loan_qty_gte_1'),
        ),
    ]
