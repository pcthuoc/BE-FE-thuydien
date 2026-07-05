import json
from datetime import date, timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View

from station.models.watershed import WatershedZone
from station.models.weather import WeatherForecast
from station.services import fetch_and_store


class WeatherForecastApiView(LoginRequiredMixin, View):
    """
    GET /api/watershed/<pk>/weather/
    Trả về dự báo mưa multimodel cho lưu vực.
    Lazy-fetch: nếu chưa có cache hôm nay → gọi API ngay.
    """

    def get(self, request, pk):
        try:
            zone = WatershedZone.objects.get(pk=pk)
        except WatershedZone.DoesNotExist:
            return JsonResponse({'error': 'Not found'}, status=404)

        force = request.GET.get('force') == '1'
        data = fetch_and_store(zone, force=force)
        if data is None:
            return JsonResponse({'error': 'Không thể lấy dữ liệu dự báo'}, status=503)

        return JsonResponse({
            'zone_id': zone.id,
            'zone_name': zone.name,
            'forecast_lat': float(zone.forecast_lat) if zone.forecast_lat else None,
            'forecast_lon': float(zone.forecast_lon) if zone.forecast_lon else None,
            **data,
        })
