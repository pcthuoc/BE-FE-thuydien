"use client";

import { useEffect, useRef } from "react";

import type { Station } from "@/lib/monitor";

const STATUS_COLOR: Record<string, string> = {
  online: "#22c55e",
  offline: "#ef4444",
  warning: "#eab308",
};

const STATUS_LABEL: Record<string, string> = {
  online: "Trực tuyến",
  offline: "Mất kết nối",
  warning: "Bảo trì",
};

// Escape HTML to prevent XSS from backend data
function esc(str: string): string {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#x27;");
}

interface MapViewProps {
  goongKey: string;
  stations: Station[];
}

export function MapView({ goongKey, stations }: MapViewProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<unknown>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    let map: import("maplibre-gl").Map;

    import("maplibre-gl").then((maplibregl) => {
      map = new maplibregl.Map({
        container: containerRef.current!,
        style: `https://tiles.goong.io/assets/goong_map_web.json?api_key=${goongKey}`,
        center: [103.654321, 22.123456],
        zoom: 8,
      });

      mapRef.current = map;

      map.on("load", () => {
        stations.forEach((station) => {
          const color = STATUS_COLOR[station.status] ?? "#94a3b8";
          const label = STATUS_LABEL[station.status] ?? station.status;

          // Tạo HTML marker
          const el = document.createElement("div");
          el.style.cssText = `
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background: ${color};
            border: 2px solid white;
            box-shadow: 0 0 0 2px ${color}40, 0 2px 6px rgba(0,0,0,0.4);
            cursor: pointer;
          `;

          // Pulse animation cho online
          if (station.status === "online") {
            el.style.animation = "pulse 2s infinite";
          }

          const popup = new maplibregl.Popup({
            offset: 14,
            closeButton: false,
            className: "goong-popup",
          }).setHTML(`
            <div style="font-family:sans-serif;padding:4px 0">
              <div style="font-weight:600;font-size:13px">${esc(station.name)}</div>
              <div style="font-size:11px;color:#64748b;margin-top:2px">${esc(station.device_id)} · ${esc(station.province)}</div>
              <div style="display:flex;align-items:center;gap:4px;margin-top:6px">
                <span style="width:8px;height:8px;border-radius:50%;background:${color};display:inline-block"></span>
                <span style="font-size:12px;font-weight:500;color:${color}">${esc(label)}</span>
              </div>
            </div>
          `);

          new maplibregl.Marker({ element: el })
            .setLngLat([station.lng, station.lat])
            .setPopup(popup)
            .addTo(map);
        });

        // Auto-fit bounds nếu có nhiều trạm
        if (stations.length > 1) {
          const bounds = stations.reduce(
            (b, s) => b.extend([s.lng, s.lat] as [number, number]),
            new maplibregl.LngLatBounds(
              [stations[0].lng, stations[0].lat],
              [stations[0].lng, stations[0].lat],
            ),
          );
          map.fitBounds(bounds, { padding: 80, maxZoom: 14 });
        } else if (stations.length === 1) {
          map.flyTo({ center: [stations[0].lng, stations[0].lat], zoom: 12 });
        }
      });
    });

    return () => {
      map?.remove();
      mapRef.current = null;
    };
  }, [goongKey, stations]);

  return (
    <>
      <style>{`
        @keyframes pulse {
          0%, 100% { box-shadow: 0 0 0 2px rgba(34,197,94,0.4), 0 2px 6px rgba(0,0,0,0.4); }
          50% { box-shadow: 0 0 0 6px rgba(34,197,94,0.15), 0 2px 6px rgba(0,0,0,0.4); }
        }
        .maplibregl-ctrl-attrib { display: none !important; }
        .goong-popup .maplibregl-popup-content {
          border-radius: 8px;
          padding: 10px 14px;
          box-shadow: 0 4px 16px rgba(0,0,0,0.15);
        }
      `}</style>
      <div ref={containerRef} className="h-full w-full rounded-lg" />
    </>
  );
}
