from django.db import models


class WatershedZone(models.Model):
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=20, default='#ef4444')
    # GeoJSON polygon coordinates stored as JSON
    coordinates = models.JSONField(help_text='List of [lng, lat] points (closed ring)')
    # Forecast point (chấm trực tiếp trên bản đồ); None → dùng centroid polygon
    forecast_lat = models.DecimalField(
        max_digits=18, decimal_places=14, null=True, blank=True,
        verbose_name='Latitude dự báo'
    )
    forecast_lon = models.DecimalField(
        max_digits=18, decimal_places=14, null=True, blank=True,
        verbose_name='Longitude dự báo'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return self.name
