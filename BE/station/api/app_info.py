"""
station/api/app_info.py
────────────────────────
Public endpoint — không cần đăng nhập.
FE dùng để lấy tên dự án, domain hiển thị trên màn hình login / header.

GET /api/v1/app-info/
"""

from django.contrib.sites.models import Site

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class AppInfoView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        site = Site.objects.get_current()

        # Lấy thêm thông tin từ SiteProfile nếu có
        try:
            profile = site.profile
            turbine_count = profile.turbine_count
            nwl  = float(profile.nwl)  if profile.nwl  else None
            dwl  = float(profile.dwl)  if profile.dwl  else None
        except Exception:
            turbine_count = None
            nwl  = None
            dwl  = None

        return Response({
            'project_name': site.name,
            'domain':       site.domain,
            'turbine_count': turbine_count,
            'nwl': nwl,
            'dwl': dwl,
        })
