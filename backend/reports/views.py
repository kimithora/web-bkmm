"""API laporan: hanya superadmin/admin BKMM."""

from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter

from accounts.permissions import IsAdminLevel

from .models import Report
from .serializers import ReportSerializer


class ReportViewSet(viewsets.ModelViewSet):
    queryset = Report.objects.select_related("generated_by").all()
    serializer_class = ReportSerializer
    permission_classes = [IsAdminLevel]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "summary"]
    ordering_fields = ["generated_at", "period_end"]

    def get_queryset(self):
        qs = super().get_queryset()
        report_type = self.request.query_params.get("type")
        if report_type:
            qs = qs.filter(report_type=report_type)
        return qs

    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)
