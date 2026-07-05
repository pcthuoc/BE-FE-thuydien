"""
station/authentication.py
─────────────────────────
Custom JWT authentication đọc token từ HttpOnly Cookie.
File này KHÔNG import rest_framework.views để tránh circular import.
"""
from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication

ACCESS_COOKIE = settings.SIMPLE_JWT.get('AUTH_COOKIE', 'access_token')


class CookieJWTAuthentication(JWTAuthentication):
    """Lấy JWT từ HttpOnly cookie thay vì Authorization header."""

    def authenticate(self, request):
        raw_token = request.COOKIES.get(ACCESS_COOKIE)
        if raw_token is None:
            return None
        validated = self.get_validated_token(raw_token)
        return self.get_user(validated), validated
