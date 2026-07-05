import json

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from ..models.watershed import WatershedZone


class WatershedZoneApiView(LoginRequiredMixin, View):
    """GET list / POST create"""

    def get(self, request):
        zones = list(WatershedZone.objects.values(
            'id', 'name', 'color', 'coordinates', 'forecast_lat', 'forecast_lon'
        ))
        # Decimal → float for JSON serialisation
        for z in zones:
            if z['forecast_lat'] is not None:
                z['forecast_lat'] = float(z['forecast_lat'])
            if z['forecast_lon'] is not None:
                z['forecast_lon'] = float(z['forecast_lon'])
        return JsonResponse({'zones': zones})

    def post(self, request):
        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        name = data.get('name', '').strip()
        color = data.get('color', '#ef4444').strip()
        coords = data.get('coordinates')

        if not name:
            return JsonResponse({'error': 'name required'}, status=400)
        if not isinstance(coords, list) or len(coords) < 3:
            return JsonResponse({'error': 'coordinates must have at least 3 points'}, status=400)

        zone = WatershedZone.objects.create(name=name, color=color, coordinates=coords)
        return JsonResponse({'id': zone.id, 'name': zone.name, 'color': zone.color, 'coordinates': zone.coordinates}, status=201)


class WatershedZoneDetailApiView(LoginRequiredMixin, View):
    """DELETE / PATCH single zone"""

    def patch(self, request, pk):
        try:
            zone = WatershedZone.objects.get(pk=pk)
        except WatershedZone.DoesNotExist:
            return JsonResponse({'error': 'Not found'}, status=404)

        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        updated = False
        for field in ('forecast_lat', 'forecast_lon'):
            if field in data:
                setattr(zone, field, data[field])
                updated = True

        if not updated:
            return JsonResponse({'error': 'No updatable fields provided'}, status=400)

        zone.save()
        return JsonResponse({
            'id': zone.id,
            'forecast_lat': float(zone.forecast_lat) if zone.forecast_lat else None,
            'forecast_lon': float(zone.forecast_lon) if zone.forecast_lon else None,
        })

    def delete(self, request, pk):
        try:
            zone = WatershedZone.objects.get(pk=pk)
        except WatershedZone.DoesNotExist:
            return JsonResponse({'error': 'Not found'}, status=404)
        zone.delete()
        return JsonResponse({'ok': True})
