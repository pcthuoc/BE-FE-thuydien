from django.db import models

from .watershed import WatershedZone


class PrecipForecast(models.Model):
    """
    Cache dự báo mưa 15 phút từ Meteoblue multimodelprecipitation-15min.
    Mỗi dòng = 1 zone × 1 ngày dự báo × 96 bước (15 phút).
    data = {
        "models": [...],
        "time": ["YYYY-MM-DD HH:MM", ...],   # 96 phần tử
        "precip_avg": [0.1, 0.0, ...],        # mm/15min, trung bình tất cả model
        "precip_models": [[...], ...],         # raw từng model (optional)
    }
    """
    zone = models.ForeignKey(
        WatershedZone,
        on_delete=models.CASCADE,
        related_name='precip_forecasts',
    )
    forecast_date = models.DateField(verbose_name='Ngày dự báo')
    fetched_at = models.DateTimeField(auto_now=True)
    data = models.JSONField(default=dict)

    class Meta:
        unique_together = ('zone', 'forecast_date')
        ordering = ['forecast_date']

    def __str__(self):
        return f'{self.zone.name} – {self.forecast_date} (15min)'

    @property
    def precip_avg(self) -> list[float]:
        """96 giá trị mưa trung bình 15 phút (mm/15min). 0.0 nếu không có."""
        return self.data.get('precip_avg', [])

    @property
    def time_axis(self) -> list[str]:
        """96 nhãn thời gian ('YYYY-MM-DD HH:MM')."""
        return self.data.get('time', [])

    def precip_at_step(self, step: int) -> float:
        """Lấy mưa tại bước 15 phút thứ `step` (0-95). Trả 0.0 nếu ngoài khoảng."""
        avg = self.precip_avg
        return avg[step] if 0 <= step < len(avg) else 0.0

    def precip_at_hour(self, hour: int) -> float:
        """Tổng mưa trong giờ thứ `hour` (0-23) = sum 4 bước 15 phút."""
        avg = self.precip_avg
        s = hour * 4
        return sum(avg[s:s + 4]) if s + 4 <= len(avg) else 0.0


class WeatherForecast(models.Model):
    """
    Cache dự báo thời tiết Meteoblue multimodel cho một lưu vực.
    Mỗi dòng = 1 zone × 1 ngày dự báo.
    hourly_data lưu raw data 1h từ API (đã slice cho ngày đó).
    """
    zone = models.ForeignKey(
        WatershedZone,
        on_delete=models.CASCADE,
        related_name='forecasts',
    )
    forecast_date = models.DateField(verbose_name='Ngày dự báo')
    fetched_at = models.DateTimeField(auto_now=True)
    # Cấu trúc: { models: [...], time: [...], precipitation: [[...], ...], ... }
    hourly_data = models.JSONField()

    class Meta:
        unique_together = ('zone', 'forecast_date')
        ordering = ['forecast_date']

    def __str__(self):
        return f'{self.zone.name} – {self.forecast_date}'

    @property
    def precipitation_avg(self) -> list[float]:
        """Trung bình mưa theo giờ (mm/h) qua tất cả model. List 24 phần tử."""
        return self.hourly_data.get('precipitation_avg', [])

    @property
    def time_axis(self) -> list[str]:
        """List giờ dự báo ('YYYY-MM-DD HH:MM'). List 24 phần tử."""
        return self.hourly_data.get('time', [])

    def precip_avg_at(self, hour: int) -> float:
        """Lấy mưa trung bình tại giờ thứ `hour` (0-23). Trả 0.0 nếu không có."""
        avg = self.precipitation_avg
        return avg[hour] if 0 <= hour < len(avg) else 0.0
