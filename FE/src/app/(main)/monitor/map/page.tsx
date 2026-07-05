import { AlertCircle, Circle, Wifi, WifiOff } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { getAppConfig, getStationsMap } from "@/lib/monitor";

import { MapView } from "./_components/map-view";

export default async function MonitorMapPage() {
  const [config, stations] = await Promise.all([getAppConfig(), getStationsMap()]);

  const online = stations.filter((s) => s.status === "online").length;
  const offline = stations.filter((s) => s.status === "offline").length;
  const warning = stations.filter((s) => s.status === "warning").length;

  return (
    <div className="flex h-[calc(100vh-var(--dashboard-header-height)-2rem)] flex-col gap-3 md:h-[calc(100vh-var(--dashboard-header-height)-3rem)]" data-content-padding="false">
      {/* Header + stats */}
      <div className="flex flex-wrap items-center justify-between gap-3 px-4 pt-4 md:px-6 md:pt-6">
        <h1 className="font-semibold text-xl">Bản đồ giám sát trạm</h1>
        <div className="flex items-center gap-2">
          <Badge variant="outline" className="gap-1.5 border-green-500/30 text-green-600">
            <Wifi className="size-3" />
            {online} Trực tuyến
          </Badge>
          <Badge variant="outline" className="gap-1.5 border-yellow-500/30 text-yellow-600">
            <AlertCircle className="size-3" />
            {warning} Bảo trì
          </Badge>
          <Badge variant="outline" className="gap-1.5 border-red-500/30 text-red-600">
            <WifiOff className="size-3" />
            {offline} Mất kết nối
          </Badge>
          <Badge variant="secondary" className="gap-1.5">
            <Circle className="size-2 fill-current" />
            {stations.length} trạm
          </Badge>
        </div>
      </div>

      {/* Map */}
      <div className="flex-1 px-4 pb-4 md:px-6 md:pb-6">
        {!config ? (
          <div className="flex h-full flex-col items-center justify-center gap-3 rounded-lg border border-dashed">
            <div className="flex size-12 items-center justify-center rounded-full bg-muted">
              <WifiOff className="size-5 text-muted-foreground" />
            </div>
            <div className="text-center">
              <p className="font-medium text-sm">Không thể tải bản đồ</p>
              <p className="mt-1 text-muted-foreground text-xs">Mất kết nối đến máy chủ. Vui lòng thử lại sau.</p>
            </div>
          </div>
        ) : (
          <MapView goongKey={config.goong_maptiles_key} stations={stations} />
        )}
      </div>
    </div>
  );
}

