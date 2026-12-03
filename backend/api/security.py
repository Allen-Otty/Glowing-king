from django.core.cache import cache
from django.http import HttpResponse
from django.utils.crypto import salted_hmac
from django.contrib.auth import get_user_model
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


class AdminLoginThrottleMiddleware:
    """Basic per-peer protection; deploy shared cache and proxy rate limits for multiple workers."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "POST" and request.path_info == "/django-admin/login/":
            peer = request.META.get("REMOTE_ADDR", "unknown")
            key = "admin-login:" + salted_hmac("elfarm-admin-login", peer).hexdigest()
            cache.add(key, 0, timeout=60)
            try:
                attempts = cache.incr(key)
            except ValueError:
                cache.add(key, 1, timeout=60)
                attempts = 1
            if attempts > 10:
                return HttpResponse("Too many sign-in attempts. Try again later.", status=429, headers={"Retry-After": "60"})
        return self.get_response(request)


class StaffTokenSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        if not self.user.is_staff:
            raise AuthenticationFailed("No active staff account found.")
        return data


class StaffRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs):
        token = RefreshToken(attrs["refresh"])
        user = get_user_model().objects.filter(
            **{api_settings.USER_ID_FIELD: token.get(api_settings.USER_ID_CLAIM)},
            is_active=True, is_staff=True
        ).first()
        if user is None:
            raise AuthenticationFailed("No active staff account found.")
        return super().validate(attrs)


class StaffTokenView(TokenObtainPairView):
    serializer_class = StaffTokenSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "staff_login"


class StaffRefreshView(TokenRefreshView):
    serializer_class = StaffRefreshSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "token_refresh"
