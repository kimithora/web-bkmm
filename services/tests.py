"""Tests izin katalog layanan."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from accounts.models import Role

from .models import Service, ServiceCategory

User = get_user_model()


class ServicePermissionTests(APITestCase):
    def setUp(self):
        category = ServiceCategory.objects.create(name="Tari")
        Service.objects.create(category=category, name="Aktif", price=Decimal("1000"))
        Service.objects.create(category=category, name="Nonaktif", price=Decimal("1000"), is_active=False)
        self.client_user = User.objects.create_user("cl", "cl@x.local", "Kuat12345!", role=Role.CLIENT)

    def test_publik_hanya_melihat_layanan_aktif(self):
        resp = self.client.get("/api/services/")
        self.assertEqual(resp.status_code, 200)
        names = [s["name"] for s in resp.data["results"]]
        self.assertEqual(names, ["Aktif"])

    def test_client_tidak_bisa_menulis_katalog(self):
        self.client.force_authenticate(self.client_user)
        category_id = ServiceCategory.objects.first().pk
        resp = self.client.post(
            "/api/services/",
            {"category": category_id, "name": "Baru", "price": "5000"},
            format="json",
        )
        self.assertEqual(resp.status_code, 403)
