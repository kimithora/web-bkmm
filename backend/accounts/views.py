"""View autentikasi, profil, dan manajemen user (berbasis token DRF)."""

from django.contrib.auth import authenticate, get_user_model, logout as django_logout
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Role
from .permissions import IsAdminLevel, IsSuperAdmin
from .serializers import (
    AdminUserCreateSerializer,
    AdminUserUpdateSerializer,
    ChangePasswordSerializer,
    LoginSerializer,
    RegisterSerializer,
    UpdateMeSerializer,
    UserSerializer,
)
from .services import find_user_by_identifier

User = get_user_model()


class RegisterView(CreateAPIView):
    """POST /api/auth/register/ — publik, role hanya client/pic_kampus."""

    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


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
        return Response({
            "token": token.key,
            "user": UserSerializer(user).data,
        })


class LogoutView(APIView):
    """POST /api/auth/logout/ — hapus token user yang sedang login."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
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
    """POST /api/auth/change-password/ — setelah ganti, semua token dihapus (login ulang)."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        Token.objects.filter(user=request.user).delete()
        return Response({"detail": "Password berhasil diubah. Silakan login kembali."})


class AdminUserViewSet(viewsets.ModelViewSet):
    """Manajemen seluruh user.

    - list/retrieve/update: superadmin & admin BKMM. Admin BKMM hanya
      melihat/mengelola client & PIC kampus (tidak bisa menyentuh akun staf).
    - create: hanya superadmin (termasuk pembuatan admin BKMM/superadmin lain).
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
