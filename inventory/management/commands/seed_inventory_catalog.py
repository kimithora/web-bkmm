"""Isi katalog produk inventaris dengan contoh busana tari dan adat BKMM.

Jalankan:  python manage.py seed_inventory_catalog

Gambar sumber tersimpan di ``inventory/seed_assets/`` lalu disalin ke
``MEDIA_ROOT/inventory/`` agar dapat tampil di katalog produk.
Idempotent: aman dijalankan ulang tanpa menggandakan data.
"""

from pathlib import Path
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from inventory.models import InventoryCategory, InventoryItem, ItemCondition

SEED_ASSETS_DIR = Path(__file__).resolve().parents[2] / "seed_assets"

CATEGORIES = {
    "tari": "Busana Tari",
    "adat": "Busana Adat",
}

ITEMS = [
    {
        "sku": "INV-BUSANA-001",
        "name": "Baju Penari Perempuan",
        "category": "tari",
        "description": "Busana tari tradisional Minang untuk penari perempuan.",
        "stock_total": 10,
        "rental_price_per_day": 50000,
        "image_source": "baju-penari-perempuan.jpg",
        "image_name": "baju-penari-perempuan.jpg",
    },
    {
        "sku": "INV-BUSANA-002",
        "name": "Baju Penari Laki-laki",
        "category": "tari",
        "description": "Busana tari tradisional Minang untuk penari laki-laki.",
        "stock_total": 10,
        "rental_price_per_day": 50000,
        "image_source": "baju-penari-laki-laki.jpg",
        "image_name": "baju-penari-laki-laki.jpg",
    },
    {
        "sku": "INV-BUSANA-003",
        "name": "Baju Pesilat Laki-laki",
        "category": "tari",
        "description": "Busana pesilat tradisional Minang untuk penampilan pencak silat.",
        "stock_total": 10,
        "rental_price_per_day": 50000,
        "image_source": "baju-pesilat-laki-laki.jpg",
        "image_name": "baju-pesilat-laki-laki.jpg",
    },
    {
        "sku": "INV-BUSANA-004",
        "name": "Baju Kuruang Tanduk",
        "category": "adat",
        "description": "Baju kuruang dengan hiasan tanduk khas busana adat Minangkabau.",
        "stock_total": 8,
        "rental_price_per_day": 75000,
        "image_source": "baju-kuruang-tanduk.jpg",
        "image_name": "baju-kuruang-tanduk.jpg",
    },
    {
        "sku": "INV-BUSANA-005",
        "name": "Baju Adat Padang Kota",
        "category": "adat",
        "description": "Busana adat Minangkabau gaya Padang Kota.",
        "stock_total": 8,
        "rental_price_per_day": 75000,
        "image_source": "baju-adat-padang-kota.jpg",
        "image_name": "baju-adat-padang-kota.jpg",
    },
    {
        "sku": "INV-BUSANA-006",
        "name": "Baju Adat Sungayang",
        "category": "adat",
        "description": "Busana adat Minangkabau gaya Sungayang.",
        "stock_total": 8,
        "rental_price_per_day": 75000,
        "image_source": "baju-adat-sungayang.jpg",
        "image_name": "baju-adat-sungayang.jpg",
    },
]


class Command(BaseCommand):
    help = "Buat kategori dan barang inventaris contoh beserta gambarnya (idempotent)."

    @transaction.atomic
    def handle(self, *args, **options):
        target_dir = Path(settings.MEDIA_ROOT) / "inventory"
        target_dir.mkdir(parents=True, exist_ok=True)

        categories = {}
        for key, name in CATEGORIES.items():
            categories[key], _ = InventoryCategory.objects.get_or_create(name=name)

        created_count = 0
        updated_count = 0
        for spec in ITEMS:
            source = SEED_ASSETS_DIR / spec["image_source"]
            if not source.is_file():
                raise FileNotFoundError(f"Gambar seed tidak ditemukan: {source}")

            destination = target_dir / spec["image_name"]
            shutil.copy2(source, destination)

            item, created = InventoryItem.objects.update_or_create(
                sku=spec["sku"],
                defaults={
                    "category": categories[spec["category"]],
                    "name": spec["name"],
                    "description": spec["description"],
                    "stock_total": spec["stock_total"],
                    "rental_price_per_day": spec["rental_price_per_day"],
                    "condition_status": ItemCondition.BAIK,
                    "image": f"inventory/{spec['image_name']}",
                    "is_active": True,
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Katalog inventaris siap: {created_count} barang baru, "
                f"{updated_count} diperbarui."
            )
        )
