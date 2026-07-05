import json
import logging

from channels.generic.websocket import AsyncJsonWebsocketConsumer

logger = logging.getLogger(__name__)


class StationConsumer(AsyncJsonWebsocketConsumer):
    """
    WebSocket consumer cho real-time station data.

    Browser connect tới ws://.../ws/stations/
    → join group "station_updates"
    → nhận mọi broadcast từ MQTT listener hoặc BE.

    Browser có thể subscribe thêm group riêng cho 1 trạm:
        send: {"action": "subscribe", "station_id": 5}
    → join group "station_5"
    """

    async def connect(self):
        self.user = self.scope.get("user")
        # Cho phép cả anonymous xem dashboard (nếu cần auth thì bỏ comment)
        # if not self.user or self.user.is_anonymous:
        #     await self.close()
        #     return

        # Join global group
        await self.channel_layer.group_add("station_updates", self.channel_name)
        await self.accept()
        logger.info("WS connected: %s", self.channel_name)

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("station_updates", self.channel_name)
        # Rời các station group đã subscribe
        for group in getattr(self, "_station_groups", []):
            await self.channel_layer.group_discard(group, self.channel_name)
        logger.info("WS disconnected: %s", self.channel_name)

    async def receive_json(self, content, **kwargs):
        action = content.get("action")

        if action == "subscribe" and content.get("station_id"):
            group = f"station_{content['station_id']}"
            if not hasattr(self, "_station_groups"):
                self._station_groups = []
            if group not in self._station_groups:
                await self.channel_layer.group_add(group, self.channel_name)
                self._station_groups.append(group)
                await self.send_json({"type": "subscribed", "group": group})

        elif action == "unsubscribe" and content.get("station_id"):
            group = f"station_{content['station_id']}"
            await self.channel_layer.group_discard(group, self.channel_name)
            if hasattr(self, "_station_groups") and group in self._station_groups:
                self._station_groups.remove(group)
                await self.send_json({"type": "unsubscribed", "group": group})

    # ── Handler cho các message type từ channel_layer ────

    async def station_data(self, event):
        """Nhận data sensor realtime."""
        await self.send_json(event["payload"])

    async def station_status(self, event):
        """Nhận cập nhật trạng thái online/offline."""
        await self.send_json(event["payload"])

    async def station_alert(self, event):
        """Nhận cảnh báo."""
        await self.send_json(event["payload"])

    async def station_ota(self, event):
        """Nhận OTA progress log."""
        await self.send_json(event["payload"])

    async def station_rainfall_reset(self, event):
        """Nhận cập nhật trạng thái reset cảm biến mưa."""
        await self.send_json(event["payload"])
