
"""
station/api/auth.py
───────────────────
JWT Auth API — lưu token trong HttpOnly Cookie.

Endpoints:
  POST /api/v1/auth/login/    → set cookie access + refresh
  GET  /api/v1/auth/me/       → user info + role
  POST /api/v1/auth/refresh/  → rotate access cookie
  POST /api/v1/auth/logout/   → blacklist + clear cookies
"""

from django.conf import settings
from django.contrib.auth import authenticate

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import RefreshToken


# ── Helper: lấy tên cookie từ settings ──────────────────
ACCESS_COOKIE  = settings.SIMPLE_JWT.get('AUTH_COOKIE', 'access_token')
REFRESH_COOKIE = settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH', 'refresh_token')
COOKIE_SECURE   = settings.SIMPLE_JWT.get('AUTH_COOKIE_SECURE', False)
COOKIE_HTTPONLY = settings.SIMPLE_JWT.get('AUTH_COOKIE_HTTP_ONLY', True)
COOKIE_SAMESITE = settings.SIMPLE_JWT.get('AUTH_COOKIE_SAMESITE', 'Lax')


def _set_token_cookies(response: Response, refresh: RefreshToken, remember: bool = True) -> None:
    """Ghi access + refresh token vào HttpOnly cookie.

    remember=True  → refresh cookie tồn tại 7 ngày (persistent)
    remember=False → refresh cookie là session cookie (xóa khi đóng browser)
    """
    access_lifetime  = settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME']
    refresh_lifetime = settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME']

    response.set_cookie(
        key=ACCESS_COOKIE,
        value=str(refresh.access_token),
        max_age=int(access_lifetime.total_seconds()),
        httponly=COOKIE_HTTPONLY,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
    )
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=str(refresh),
        # remember=False → max_age=None → session cookie (hết khi đóng browser)
        max_age=int(refresh_lifetime.total_seconds()) if remember else None,
        httponly=COOKIE_HTTPONLY,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path='/api/v1/auth/refresh/',   # giới hạn path để bảo mật
    )


def _clear_token_cookies(response: Response) -> None:
    """Xoá cả 2 cookie."""
    response.delete_cookie(ACCESS_COOKIE)
    response.delete_cookie(REFRESH_COOKIE, path='/api/v1/auth/refresh/')


def _user_data(user) -> dict:
    """Trả về dict thông tin user + role từ Profile."""
    try:
        profile = user.profile
        role         = profile.role
        display_name = profile.display_name
        phone        = profile.phone
        organization = profile.organization
    except Exception:
        role = 'viewer'
        display_name = ''
        phone = ''
        organization = ''

    return {
        'id':           user.pk,
        'username':     user.username,
        'email':        user.email,
        'display_name': display_name or user.get_full_name() or user.username,
        'role':         role,
        'phone':        phone,
        'organization': organization,
    }


# ── Rate limiting ──────────────────────────────────────────
class LoginRateThrottle(AnonRateThrottle):
    """Tối đa 10 lần login / phút mỗi IP.
    Override rate trong settings: THROTTLE_RATES['login'] = '5/min'
    """
    scope = 'login'


# ── Views ─────────────────────────────────────────────────

class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes   = [LoginRateThrottle]

    def post(self, request):
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '')

        if not username or not password:
            return Response(
                {'detail': 'username và password là bắt buộc.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(request, username=username, password=password)
        if user is None:
            return Response(
                {'detail': 'Tên đăng nhập hoặc mật khẩu không đúng.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.is_active:
            return Response(
                {'detail': 'Tài khoản đã bị khoá.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        remember = bool(request.data.get('remember_me', True))

        refresh = RefreshToken.for_user(user)
        response = Response(
            {'detail': 'Đăng nhập thành công.', 'user': _user_data(user)},
            status=status.HTTP_200_OK,
        )
        _set_token_cookies(response, refresh, remember=remember)
        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(_user_data(request.user), status=status.HTTP_200_OK)


class RefreshView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE)
        if not raw_refresh:
            return Response(
                {'detail': 'Refresh token không tồn tại.', 'code': 'token_missing'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            refresh = RefreshToken(raw_refresh)
            # ROTATE_REFRESH_TOKENS=True → token cũ tự bị blacklist
        except TokenError as exc:
            return Response(
                {'detail': str(exc), 'code': 'token_invalid'},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        response = Response({'detail': 'Token đã được làm mới.'}, status=status.HTTP_200_OK)
        _set_token_cookies(response, refresh)
        return response


class LogoutView(APIView):
    permission_classes = [AllowAny]   # phải AllowAny vì access token có thể đã hết hạn

    def post(self, request):
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE)
        if raw_refresh:
            try:
                token = RefreshToken(raw_refresh)
                token.blacklist()
            except (TokenError, InvalidToken):
                pass   # token đã hết hạn hoặc bị blacklist rồi — vẫn clear cookie

        response = Response({'detail': 'Đăng xuất thành công.'}, status=status.HTTP_200_OK)
        _clear_token_cookies(response)
        return response
