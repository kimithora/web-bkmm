"""View autentikasi (password + OTP email), profil, dan manajemen user.

Alur OTP:
- Register: akun dibuat nonaktif → OTP dikirim → verifikasi mengaktifkan akun.
- Lupa password: OTP diverifikasi → token reset sekali pakai → password baru.
- Login & ganti password tetap memakai password (ganti password wajib password lama).

Respons endpoint lupa/kirim-ulang OTP selalu generik untuk mencegah
account enumeration (tidak membedakan email terdaftar atau tidak).
"""

from django.contrib.auth import authenticate, get_user_model, logout as django_logout
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import OTPPurpose, Role, SecurityEvent
from .permissions import IsAdminLevel, IsSuperAdmin
from .serializers import (
    AdminUserCreateSerializer,
    AdminUserUpdateSerializer,
    ChangePasswordSerializer,
    ConfirmPasswordResetSerializer,
    EmailRequestSerializer,
    LoginSerializer,
    RegisterSerializer,
    UpdateMeSerializer,
    UserSerializer,
    VerifyEmailOTPSerializer,
    VerifyRegistrationSerializer,
)
from .services import (
    GENERIC_OTP_ERROR,
    RESET_TOKEN_TTL_MINUTES,
    OTPError,
    OTPCooldownError,
    confirm_password_reset,
    find_user_by_email,
    find_user_by_identifier,
    issue_otp_challenge,
    issue_password_reset_token,
    log_security_event,
    send_otp_email,
    verify_otp,
)
from .throttles import OTPRequestThrottle, OTPVerifyThrottle

User = get_user_model()

_GENERIC_SENT = {"detail": "Jika email terdaftar, kode OTP telah dikirim."}


def _cooldown_response(exc):
    return Response(
        {"detail": str(exc), "retry_after_seconds": exc.retry_after_seconds},
        status=status.HTTP_429_TOO_MANY_REQUESTS,
    )


def _send_otp(user, purpose):
    """Terbitkan + kirim OTP. Bisa melempar OTPCooldownError / error SMTP."""
    _challenge, code = issue_otp_challenge(user, purpose)
    send_otp_email(user, purpose, code)


class RegisterView(CreateAPIView):
    """POST /api/auth/register/ — publik; akun nonaktif sampai OTP diverifikasi."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [OTPRequestThrottle]
    throttle_scope = "otp_request"
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        log_security_event(
            SecurityEvent.REGISTRATION_STARTED, request=request, user=user, email=user.email
        )
        try:
            _send_otp(user, OTPPurpose.REGISTRATION)
        except Exception:  # noqa: BLE001 — SMTP gagal; user bisa meminta kirim ulang
            log_security_event(
                SecurityEvent.OTP_VERIFICATION_FAILED,
                request=request, user=user, email=user.email,
                metadata={"purpose": OTPPurpose.REGISTRATION, "stage": "send_failed"},
            )
            return Response(
                {
                    "detail": "Akun berhasil dibuat tetapi OTP gagal dikirim. Silakan gunakan kirim ulang OTP.",
                    "user": UserSerializer(user).data,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        log_security_event(
            SecurityEvent.OTP_REQUESTED,
            request=request, user=user, email=user.email,
            metadata={"purpose": OTPPurpose.REGISTRATION},
        )
        return Response(
            {
                "detail": "Registrasi berhasil. Kode OTP verifikasi telah dikirim ke email Anda.",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyRegistrationView(APIView):
    """POST /api/auth/verify-registration/ — aktifkan akun dengan OTP."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [OTPVerifyThrottle]
    throttle_scope = "otp_verify"

    def post(self, request):
        serializer = VerifyRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier = serializer.validated_data["username_or_email"].strip()
        user = find_user_by_identifier(identifier)
        if user is None or user.is_active:
            log_security_event(
                SecurityEvent.OTP_VERIFICATION_FAILED,
                request=request, user=user, email=identifier,
                metadata={"purpose": OTPPurpose.REGISTRATION},
            )
            return Response({"detail": GENERIC_OTP_ERROR}, status=status.HTTP_400_BAD_REQUEST)
        try:
            verify_otp(user, OTPPurpose.REGISTRATION, serializer.validated_data["otp"])
        except OTPError as exc:
            log_security_event(
                SecurityEvent.OTP_VERIFICATION_FAILED,
                request=request, user=user, email=user.email,
                metadata={"purpose": OTPPurpose.REGISTRATION},
            )
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        if user.role == Role.PIC_KAMPUS:
            # PIC kampus belum bisa login: menunggu persetujuan admin/superadmin.
            log_security_event(
                SecurityEvent.OTP_VERIFIED,
                request=request, user=user, email=user.email,
                metadata={"purpose": OTPPurpose.REGISTRATION, "stage": "pending_approval"},
            )
            log_security_event(
                SecurityEvent.REGISTRATION_VERIFIED, request=request, user=user, email=user.email
            )
            return Response({
                "detail": "Email berhasil diverifikasi. Akun PIC kampus Anda masih menunggu "
                          "persetujuan admin BKMM sebelum dapat login.",
                "user": UserSerializer(user).data,
                "pending_approval": True,
            }, status=status.HTTP_200_OK)
        user.is_active = True
        user.save()
        log_security_event(
            SecurityEvent.OTP_VERIFIED,
            request=request, user=user, email=user.email,
            metadata={"purpose": OTPPurpose.REGISTRATION},
        )
        log_security_event(
            SecurityEvent.REGISTRATION_VERIFIED, request=request, user=user, email=user.email
        )
        return Response({
            "detail": "Email berhasil diverifikasi. Silakan login.",
            "user": UserSerializer(user).data,
        })


class ResendRegistrationOTPView(APIView):
    """POST /api/auth/resend-registration-otp/ — kirim ulang OTP registrasi."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [OTPRequestThrottle]
    throttle_scope = "otp_request"

    def post(self, request):
        serializer = EmailRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = find_user_by_email(email)
        if user is not None and not user.is_active:
            try:
                _send_otp(user, OTPPurpose.REGISTRATION)
            except OTPCooldownError as exc:
                return _cooldown_response(exc)
            except Exception:  # noqa: BLE001
                log_security_event(
                    SecurityEvent.OTP_VERIFICATION_FAILED,
                    request=request, user=user, email=email,
                    metadata={"purpose": OTPPurpose.REGISTRATION, "stage": "send_failed"},
                )
                return Response(
                    {"detail": "OTP gagal dikirim. Silakan coba lagi beberapa saat lagi."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            log_security_event(
                SecurityEvent.OTP_REQUESTED,
                request=request, user=user, email=email,
                metadata={"purpose": OTPPurpose.REGISTRATION},
            )
        return Response({
            "detail": "Jika email terdaftar dan belum terverifikasi, kode OTP baru telah dikirim."
        })


class ForgotPasswordView(APIView):
    """POST /api/auth/forgot-password/ — selalu respons generik (anti-enumeration)."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [OTPRequestThrottle]
    throttle_scope = "otp_request"

    def post(self, request):
        serializer = EmailRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = find_user_by_email(email)
        if user is not None and user.is_active:
            try:
                _send_otp(user, OTPPurpose.PASSWORD_RESET)
                log_security_event(
                    SecurityEvent.OTP_REQUESTED,
                    request=request, user=user, email=email,
                    metadata={"purpose": OTPPurpose.PASSWORD_RESET},
                )
            except Exception:  # noqa: BLE001 — cooldown/SMTP: tetap generik
                pass
        return Response(_GENERIC_SENT)


class ResendPasswordResetOTPView(APIView):
    """POST /api/auth/resend-password-reset-otp/ — kirim ulang OTP reset password."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [OTPRequestThrottle]
    throttle_scope = "otp_request"

    def post(self, request):
        serializer = EmailRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = find_user_by_email(email)
        if user is not None and user.is_active:
            try:
                _send_otp(user, OTPPurpose.PASSWORD_RESET)
            except OTPCooldownError as exc:
                return _cooldown_response(exc)
            except Exception:  # noqa: BLE001
                return Response(_GENERIC_SENT)
            log_security_event(
                SecurityEvent.OTP_REQUESTED,
                request=request, user=user, email=email,
                metadata={"purpose": OTPPurpose.PASSWORD_RESET},
            )
        return Response(_GENERIC_SENT)


class VerifyPasswordResetOTPView(APIView):
    """POST /api/auth/verify-password-reset-otp/ — OTP benar → token reset sekali pakai."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [OTPVerifyThrottle]
    throttle_scope = "otp_verify"

    def post(self, request):
        serializer = VerifyEmailOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = find_user_by_email(email)
        if user is None or not user.is_active:
            log_security_event(
                SecurityEvent.OTP_VERIFICATION_FAILED,
                request=request, user=user, email=email,
                metadata={"purpose": OTPPurpose.PASSWORD_RESET},
            )
            return Response({"detail": GENERIC_OTP_ERROR}, status=status.HTTP_400_BAD_REQUEST)
        try:
            challenge = verify_otp(
                user, OTPPurpose.PASSWORD_RESET, serializer.validated_data["otp"]
            )
        except OTPError as exc:
            log_security_event(
                SecurityEvent.OTP_VERIFICATION_FAILED,
                request=request, user=user, email=email,
                metadata={"purpose": OTPPurpose.PASSWORD_RESET},
            )
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        reset_token = issue_password_reset_token(challenge)
        log_security_event(
            SecurityEvent.PASSWORD_RESET_OTP_VERIFIED, request=request, user=user, email=email
        )
        return Response({
            "detail": "Kode OTP benar. Gunakan token berikut untuk membuat password baru.",
            "reset_token": reset_token,
            "expires_in_minutes": RESET_TOKEN_TTL_MINUTES,
        })


class ConfirmPasswordResetView(APIView):
    """POST /api/auth/confirm-password-reset/ — tukar token reset dengan password baru."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [OTPVerifyThrottle]
    throttle_scope = "otp_verify"

    def post(self, request):
        serializer = ConfirmPasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = confirm_password_reset(
                serializer.validated_data["reset_token"],
                serializer.validated_data["new_password"],
            )
        except DjangoValidationError as exc:
            return Response(
                {"detail": list(exc.messages)}, status=status.HTTP_400_BAD_REQUEST
            )
        except OTPError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        log_security_event(
            SecurityEvent.PASSWORD_RESET_COMPLETED, request=request, user=user, email=user.email
        )
        return Response({
            "detail": "Password berhasil diubah. Silakan login dengan password baru."
        })


class LoginView(APIView):
    """POST /api/auth/login/ — body: {username_or_email, password} -> {token, user}."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier = serializer.validated_data["username_or_email"].strip()
        password = serializer.validated_data["password"]

        candidate = find_user_by_identifier(identifier)
        username = candidate.username if candidate else identifier
        user = authenticate(request, username=username, password=password)
        if user is None:
            log_security_event(
                SecurityEvent.LOGIN_FAILED, request=request, user=candidate, email=identifier
            )
            return Response(
                {"detail": "Username/email atau password salah."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if not user.is_active:
            return Response(
                {"detail": "Akun tidak aktif. Hubungi admin BKMM."},
                status=status.HTTP_403_FORBIDDEN,
            )
        token, _ = Token.objects.get_or_create(user=user)
        log_security_event(
            SecurityEvent.LOGIN_SUCCEEDED, request=request, user=user, email=user.email
        )
        return Response({
            "token": token.key,
            "user": UserSerializer(user).data,
        })


class LogoutView(APIView):
    """POST /api/auth/logout/ — hapus token user yang sedang login."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        log_security_event(SecurityEvent.LOGOUT, request=request, user=request.user)
        Token.objects.filter(user=request.user).delete()
        django_logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(RetrieveUpdateAPIView):
    """GET/PATCH /api/auth/me/ — profil user yang sedang login."""

    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return UpdateMeSerializer
        return UserSerializer


class ChangePasswordView(APIView):
    """POST /api/auth/change-password/ — wajib password lama; semua token dicabut."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        log_security_event(
            SecurityEvent.PASSWORD_CHANGED, request=request, user=request.user
        )
        Token.objects.filter(user=request.user).delete()
        return Response({"detail": "Password berhasil diubah. Silakan login kembali."})


class AdminUserViewSet(viewsets.ModelViewSet):
    """Manajemen seluruh user.

    - list/retrieve/update: superadmin & admin BKMM. Admin BKMM hanya
      melihat/mengelola client & PIC kampus (tidak bisa menyentuh akun staf).
    - create: hanya superadmin (akun langsung aktif, tanpa OTP).
    - delete: tidak bisa menghapus akun sendiri.
    """

    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action == "create":
            return [IsSuperAdmin()]
        return [IsAdminLevel()]

    def get_queryset(self):
        qs = User.objects.select_related("profile").order_by("-date_joined")
        if self.request.user.role == Role.ADMIN_BKMM:
            qs = qs.filter(role__in=(Role.CLIENT, Role.PIC_KAMPUS))
        role_filter = self.request.query_params.get("role")
        if role_filter:
            qs = qs.filter(role=role_filter)
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(
                Q(username__icontains=search) | Q(email__icontains=search)
                | Q(first_name__icontains=search) | Q(last_name__icontains=search)
            )
        return qs

    def get_serializer_class(self):
        if self.action == "create":
            return AdminUserCreateSerializer
        if self.action in ("update", "partial_update"):
            return AdminUserUpdateSerializer
        return UserSerializer

    def perform_destroy(self, instance):
        if instance.pk == self.request.user.pk:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({"detail": "Anda tidak dapat menghapus akun sendiri."})
        instance.delete()
