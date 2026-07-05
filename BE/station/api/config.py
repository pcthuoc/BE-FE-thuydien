"""
station/api/config.py
──────────────────────
Cấu hình nhạy cảm phía client — yêu cầu đăng nhập.
Không bao giờ trả key này về endpoint public.

GET /api/v1/config/
"""

from django.conf import settings

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


class ClientConfigView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            'goong_maptiles_key': getattr(settings, 'GOONG_MAPTILES_KEY', ''),
        })
