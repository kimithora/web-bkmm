"""Routing URL API untuk aplikasi accounts (di-include di /api/auth/)."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AdminUserViewSet,
    ChangePasswordView,
    ConfirmPasswordResetView,
    ForgotPasswordView,
    LoginView,
    LogoutView,
    MeView,
    RegisterView,
    ResendPasswordResetOTPView,
    ResendRegistrationOTPView,
    VerifyPasswordResetOTPView,
    VerifyRegistrationView,
)

router = DefaultRouter()
router.register("users", AdminUserViewSet, basename="admin-user")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("verify-registration/", VerifyRegistrationView.as_view(), name="auth-verify-registration"),
    path("resend-registration-otp/", ResendRegistrationOTPView.as_view(), name="auth-resend-registration-otp"),
    path("forgot-password/", ForgotPasswordView.as_view(), name="auth-forgot-password"),
    path("verify-password-reset-otp/", VerifyPasswordResetOTPView.as_view(), name="auth-verify-password-reset-otp"),
    path("resend-password-reset-otp/", ResendPasswordResetOTPView.as_view(), name="auth-resend-password-reset-otp"),
    path("confirm-password-reset/", ConfirmPasswordResetView.as_view(), name="auth-confirm-password-reset"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),
    path("", include(router.urls)),
]
