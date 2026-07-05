from django.urls import path

from . import consumers

websocket_urlpatterns = [
    path("ws/stations/", consumers.StationConsumer.as_asgi()),
]
