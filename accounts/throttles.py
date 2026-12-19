"""Rate limiting khusus endpoint OTP (dikonfigurasi via ``DEFAULT_THROTTLE_RATES``).

- ``otp_request``: membatasi permintaan/pengiriman ulang OTP per IP.
- ``otp_verify``: membatasi percobaan verifikasi per IP.
Batasan per akun (cooldown 60 detik, maks. 5 percobaan, kedaluwarsa 5 menit)
diterapkan terpisah di ``accounts/services.py``.
"""

from rest_framework.throttling import ScopedRateThrottle


class OTPRequestThrottle(ScopedRateThrottle):
    scope = "otp_request"


class OTPVerifyThrottle(ScopedRateThrottle):
    scope = "otp_verify"
