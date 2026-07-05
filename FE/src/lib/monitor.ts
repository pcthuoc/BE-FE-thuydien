import { apiFetch } from "@/lib/api";

export interface AppConfig {
  goong_maptiles_key: string;
}

export interface Station {
  id: number;
  name: string;
  device_id: string;
  plant_code: string;
  province: string;
  lat: number;
  lng: number;
  status: "online" | "offline" | "warning";
  last_seen_at: string;
}

export async function getAppConfig(): Promise<AppConfig | null> {
  try {
    return await apiFetch<AppConfig>("/api/v1/config/");
  } catch {
    return null;
  }
}

export async function getStationsMap(): Promise<Station[]> {
  try {
    return await apiFetch<Station[]>("/api/v1/stations/map/");
  } catch {
    return [];
  }
}
