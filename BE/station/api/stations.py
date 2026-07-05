"""
station/api/stations.py
────────────────────────
Endpoints liên quan đến stations cho FE.

GET  /api/v1/stations/              → danh sách trạm
POST /api/v1/stations/              → tạo trạm mới (engineer+)
GET  /api/v1/stations/map/          → danh sách trạm + trạng thái cho bản đồ
GET  /api/v1/stations/<id>/         → chi tiết 1 trạm
PUT  /api/v1/stations/<id>/         → cập nhật trạm (engineer+)
DELETE /api/v1/stations/<id>/       → xóa trạm (engineer+)
"""

from decimal import Decimal, InvalidOperation

from django.utils import timezone

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from station.models import Profile, Station

OFFLINE_THRESHOLD_MINUTES = 10

STATION_WRITE_ROLES = {Profile.ROLE_ADMIN, Profile.ROLE_MANAGER, Profile.ROLE_ENGINEER}


def _has_write_permission(user) -> bool:
    if user.is_superuser:
        return True
    profile = getattr(user, "profile", None)
    if not profile:
        return False
    return profile.role in STATION_WRITE_ROLES


def _station_status_derived(station: Station) -> str:
    """Tính trạng thái hiển thị (online/offline/maintenance) từ last_seen_at."""
    if station.station_status == Station.STATION_STATUS_MAINTENANCE:
        return "maintenance"
    threshold = timezone.now() - timezone.timedelta(minutes=OFFLINE_THRESHOLD_MINUTES)
    if station.last_seen_at and station.last_seen_at >= threshold:
        return "online"
    return "offline"


def _serialize_station(station: Station) -> dict:
    return {
        "id":           station.id,
        "device_id":    station.device_id,
        "name":         station.name,
        "plant_code":   station.plant_code,
        "province_code": station.province_code,
        "province":     station.get_province_code_display(),
        "lat":          float(station.latitude)  if station.latitude  else None,
        "lng":          float(station.longitude) if station.longitude else None,
        "status":       _station_status_derived(station),
        "station_status": station.station_status,
        "is_active":    station.is_active,
        "debug_mode":   station.debug_mode,
        "last_seen_at": station.last_seen_at.isoformat() if station.last_seen_at else None,
        "firmware_version": station.device_firmware_version,
    }


def _to_decimal(value) -> "Decimal | None":
    """Chuyển float/string → Decimal an toàn, tránh floating-point precision issues."""
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


class StationsListCreateView(APIView):
    """GET: danh sách — POST: tạo mới"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Station.objects.filter(is_active=True).order_by("name")
        return Response([_serialize_station(s) for s in qs])

    def post(self, request):
        if not _has_write_permission(request.user):
            return Response(
                {"detail": "Bạn không đủ quyền để thêm trạm."},
                status=status.HTTP_403_FORBIDDEN,
            )

        data = request.data
        required = ["name", "plant_code", "province_code"]
        missing = [f for f in required if not data.get(f)]
        if missing:
            return Response(
                {"detail": f"Thiếu trường bắt buộc: {', '.join(missing)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Kiểm tra duplicate plant_code
        if Station.objects.filter(plant_code=data["plant_code"]).exists():
            return Response(
                {"detail": f"Ký hiệu công trình '{data['plant_code']}' đã tồn tại."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            station = Station(
                name=data["name"],
                plant_code=data["plant_code"],
                province_code=data["province_code"],
                latitude=_to_decimal(data.get("latitude")),
                longitude=_to_decimal(data.get("longitude")),
            )
            station.full_clean()
            station.save()

            # Đăng ký MQTT device
            try:
                from mqtt_service.device_manager import register_device, _generate_device_password
                if not station.mqtt_password:
                    station.mqtt_password = _generate_device_password()
                    station.save(update_fields=["mqtt_password"])
                register_device(station.device_id, station.mqtt_password)
            except Exception:
                pass  # Không chặn nếu MQTT không khả dụng

            return Response(_serialize_station(station), status=status.HTTP_201_CREATED)
        except Exception as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class StationDetailView(APIView):
    """GET/PUT/DELETE cho 1 trạm cụ thể"""
    permission_classes = [IsAuthenticated]

    def _get_station(self, pk: int):
        try:
            return Station.objects.get(pk=pk)
        except Station.DoesNotExist:
            return None

    def get(self, request, pk: int):
        station = self._get_station(pk)
        if not station:
            return Response({"detail": "Không tìm thấy trạm."}, status=status.HTTP_404_NOT_FOUND)
        return Response(_serialize_station(station))

    def put(self, request, pk: int):
        if not _has_write_permission(request.user):
            return Response(
                {"detail": "Bạn không đủ quyền để cập nhật trạm."},
                status=status.HTTP_403_FORBIDDEN,
            )
        station = self._get_station(pk)
        if not station:
            return Response({"detail": "Không tìm thấy trạm."}, status=status.HTTP_404_NOT_FOUND)

        data = request.data
        updatable = ["name", "plant_code", "province_code", "latitude", "longitude",
                     "station_status", "is_active", "debug_mode"]
        for field in updatable:
            if field in data:
                # Chuyển đổi Decimal an toàn cho lat/lng
                if field in ("latitude", "longitude"):
                    setattr(station, field, _to_decimal(data[field]))
                else:
                    setattr(station, field, data[field])

        try:
            station.full_clean()
            station.save()
            return Response(_serialize_station(station))
        except Exception as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int):
        if not _has_write_permission(request.user):
            return Response(
                {"detail": "Bạn không đủ quyền để xóa trạm."},
                status=status.HTTP_403_FORBIDDEN,
            )
        station = self._get_station(pk)
        if not station:
            return Response({"detail": "Không tìm thấy trạm."}, status=status.HTTP_404_NOT_FOUND)

        device_id = station.device_id
        station.delete()

        try:
            from mqtt_service.device_manager import delete_device
            delete_device(device_id)
        except Exception:
            pass

        return Response(status=status.HTTP_204_NO_CONTENT)


class StationsMapView(APIView):
    """GET /api/v1/stations/map/ — danh sách trạm có tọa độ cho bản đồ"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        stations = (
            Station.objects
            .filter(is_active=True)
            .exclude(latitude=None)
            .exclude(longitude=None)
        )
        return Response([_serialize_station(s) for s in stations])
