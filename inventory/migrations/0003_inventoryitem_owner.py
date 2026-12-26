from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('inventory', '0002_campus_loan'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='inventoryitem',
            name='owner',
            field=models.ForeignKey(blank=True, help_text='Kosongkan untuk inventaris milik BKMM. Isi jika barang milik kampus.', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='inventory_items', to=settings.AUTH_USER_MODEL, verbose_name='pemilik (PIC kampus)'),
        ),
        migrations.AddField(
            model_name='inventoryitem',
            name='owner_campus',
            field=models.CharField(blank=True, max_length=150, verbose_name='kampus pemilik'),
        ),
    ]
