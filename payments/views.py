"""API pembayaran: pemilik booking membuat pembayaran, staf memverifikasi."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsAdminLevel

from .models import Payment
from .serializers import PaymentSerializer
from .services import verify_payment


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related("booking", "verified_by").all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [OrderingFilter]
    ordering_fields = ["created_at", "amount"]

    def get_permissions(self):
        if self.action in ("verify", "reject"):
            return [IsAdminLevel()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_admin_level:
            qs = qs.filter(booking__customer=self.request.user)
        booking = self.request.query_params.get("booking")
        if booking:
            qs = qs.filter(booking_id=booking)
        payment_status = self.request.query_params.get("status")
        if payment_status:
            qs = qs.filter(status=payment_status)
        return qs

    def perform_create(self, serializer):
        # Status pembayaran baru selalu pending; tidak bisa dipilih pemohon.
        serializer.save(status="pending")

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        return self._process(request, approve=True)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        return self._process(request, approve=False)

    def _process(self, request, approve):
        payment = self.get_object()
        try:
            payment = verify_payment(payment, verifier=request.user, approve=approve)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(PaymentSerializer(payment).data)
