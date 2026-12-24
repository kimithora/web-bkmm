"""Serializer Django REST Framework untuk aplikasi accounts."""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Q
from rest_framework import serializers

from .models import Role, UserProfile
from .services import PUBLIC_REGISTRATION_ROLES, create_user_account

User = get_user_model()

PROFILE_FIELDS = ("phone", "address", "birth_date", "campus_name")


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["phone", "address", "birth_date", "campus_name", "rekomendasi_pdf", "is_approved"]


class UserSerializer(serializers.ModelSerializer):
    """Representasi user standar (respons login, /me, daftar user)."""

    profile = UserProfileSerializer(read_only=True)
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name",
            "role", "role_display", "is_active", "date_joined", "profile",
        ]
        read_only_fields = fields


def _check_email_available(email, exclude_pk=None):
    qs = User.objects.filter(email__iexact=email)
    if exclude_pk is not None:
        qs = qs.exclude(pk=exclude_pk)
    if qs.exists():
        raise serializers.ValidationError({"email": "Email sudah digunakan akun lain."})
    return email


def _validate_password_strength(password, user=None):
    try:
        validate_password(password, user=user)
    except DjangoValidationError as exc:
        raise serializers.ValidationError({"password": list(exc.messages)})
    return password


def _validate_pic_campus(role, campus_name, attrs):
    if role == Role.PIC_KAMPUS and not (campus_name or "").strip():
        raise serializers.ValidationError(
            {"campus_name": "PIC kampus wajib mengisi nama kampus."}
        )
    return attrs


class RegisterSerializer(serializers.ModelSerializer):
    """Registrasi publik: hanya boleh memilih role client / pic_kampus.

    Akun hasil registrasi publik berstatus nonaktif sampai OTP terverifikasi
    (``activate_immediately`` hanya untuk pembuatan akun oleh superadmin).
    """

    activate_immediately = False

    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    role = serializers.ChoiceField(
        choices=[(r.value, r.label) for r in Role if r in PUBLIC_REGISTRATION_ROLES],
        required=False,
        default=Role.CLIENT,
    )
    phone = serializers.CharField(required=False, allow_blank=True, default="")
    address = serializers.CharField(required=False, allow_blank=True, default="")
    birth_date = serializers.DateField(required=False, allow_null=True)
    campus_name = serializers.CharField(required=False, allow_blank=True, default="")
    rekomendasi_pdf = serializers.FileField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = [
            "username", "email", "first_name", "last_name", "password",
            "role", "phone", "address", "birth_date", "campus_name", "rekomendasi_pdf",
        ]

    def validate_email(self, value):
        return _check_email_available(value)

    def validate_password(self, value):
        return _validate_password_strength(value)

    def validate(self, attrs):
        role = attrs.get("role", Role.CLIENT)
        campus_name = attrs.get("campus_name", "")
        if role == Role.PIC_KAMPUS:
            if not (campus_name or "").strip():
                raise serializers.ValidationError(
                    {"campus_name": "PIC kampus wajib mengisi nama kampus."}
                )
            # Surat rekomendasi wajib untuk pendaftaran publik (bukan buatan admin).
            if not self.activate_immediately and not attrs.get("rekomendasi_pdf"):
                raise serializers.ValidationError(
                    {"rekomendasi_pdf": "PIC kampus wajib mengunggah PDF rekomendasi dari kampus asal."}
                )
        return attrs

    def create(self, validated_data):
        profile_data = {f: validated_data.pop(f) for f in PROFILE_FIELDS if f in validated_data}
        rekomendasi = validated_data.pop("rekomendasi_pdf", None)
        if not self.activate_immediately:
            validated_data["is_active"] = False
        user = create_user_account(profile_data=profile_data, **validated_data)
        if rekomendasi is not None:
            user.profile.rekomendasi_pdf = rekomendasi
            user.profile.save(update_fields=["rekomendasi_pdf"])
        return user


class AdminUserCreateSerializer(RegisterSerializer):
    """Pembuatan user oleh superadmin: semua role boleh dipilih; akun langsung aktif."""

    activate_immediately = True

    role = serializers.ChoiceField(choices=Role.choices, required=False, default=Role.CLIENT)

    def validate_role(self, value):
        return value  # semua role sah di layer ini; permission dicek di view


class UpdateMeSerializer(serializers.ModelSerializer):
    """Update profil oleh user yang sedang login (role tidak bisa diubah)."""

    phone = serializers.CharField(required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True)
    birth_date = serializers.DateField(required=False, allow_null=True)
    campus_name = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ["email", "first_name", "last_name", "phone", "address", "birth_date", "campus_name"]

    def validate_email(self, value):
        return _check_email_available(value, exclude_pk=self.instance.pk)

    def validate(self, attrs):
        campus = attrs.get("campus_name", getattr(self.instance.profile, "campus_name", ""))
        return _validate_pic_campus(self.instance.role, campus, attrs)

    def update(self, instance, validated_data):
        profile_data = {f: validated_data.pop(f) for f in PROFILE_FIELDS if f in validated_data}
        instance = super().update(instance, validated_data)
        profile = instance.profile
        for field, value in profile_data.items():
            setattr(profile, field, value)
        profile.save()
        return instance


class AdminUserUpdateSerializer(UpdateMeSerializer):
    """Update user oleh staf: bisa mengubah role & status aktif."""

    role = serializers.ChoiceField(choices=Role.choices, required=False)

    class Meta(UpdateMeSerializer.Meta):
        fields = UpdateMeSerializer.Meta.fields + ["role", "is_active"]

    def validate(self, attrs):
        role = attrs.get("role", self.instance.role)
        # Larangan mengubah role sendiri agar superadmin tidak terkunci keluar.
        request = self.context.get("request")
        if request is not None and request.user.pk == self.instance.pk and role != self.instance.role:
            raise serializers.ValidationError({"role": "Anda tidak dapat mengubah role akun sendiri."})
        campus = attrs.get("campus_name", getattr(self.instance.profile, "campus_name", ""))
        return _validate_pic_campus(role, campus, attrs)


def _otp_code_field():
    return serializers.RegexField(
        regex=r"^\d{6}$",
        max_length=6,
        trim_whitespace=True,
        error_messages={"invalid": "Kode OTP harus berupa 6 digit angka."},
    )


class EmailRequestSerializer(serializers.Serializer):
    """Body untuk permintaan/kirim-ulang OTP berdasarkan email."""

    email = serializers.EmailField()


class VerifyRegistrationSerializer(serializers.Serializer):
    username_or_email = serializers.CharField()
    otp = _otp_code_field()


class VerifyEmailOTPSerializer(serializers.Serializer):
    """Verifikasi OTP reset password berdasarkan email."""

    email = serializers.EmailField()
    otp = _otp_code_field()


class ConfirmPasswordResetSerializer(serializers.Serializer):
    reset_token = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate_new_password(self, value):
        return _validate_password_strength(value)


class LoginSerializer(serializers.Serializer):
    username_or_email = serializers.CharField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True, style={"input_type": "password"})
    new_password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate_current_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Password saat ini salah.")
        return value

    def validate_new_password(self, value):
        user = self.context["request"].user
        _validate_password_strength(value, user=user)
        if user.check_password(value):
            raise serializers.ValidationError({"new_password": "Password baru harus berbeda dari password saat ini."})
        return value
