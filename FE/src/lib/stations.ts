/**
 * lib/stations.ts
 * ───────────────
 * Client-side API helpers cho stations CRUD.
 * Dùng apiFetch → tự động xử lý cookie auth + refresh.
 */

import { apiFetch, ApiError } from "@/lib/api";

export interface Station {
  id: number;
  device_id: string;
  name: string;
  plant_code: string;
  province_code: string;
  province: string;
  lat: number | null;
  lng: number | null;
  status: "online" | "offline" | "maintenance";
  station_status: "online" | "offline" | "maintenance";
  is_active: boolean;
  debug_mode: boolean;
  last_seen_at: string | null;
  firmware_version: string;
}

export interface CreateStationInput {
  name: string;
  plant_code: string;
  province_code: string;
  latitude?: number | null;
  longitude?: number | null;
}

export interface UpdateStationInput {
  name?: string;
  plant_code?: string;
  province_code?: string;
  latitude?: number | null;
  longitude?: number | null;
  station_status?: Station["station_status"];
  is_active?: boolean;
  debug_mode?: boolean;
}

// ── List ───────────────────────────────────────────────

export async function getStations(): Promise<Station[]> {
  return apiFetch<Station[]>("/api/v1/stations/");
}

export async function getStationsMap(): Promise<Station[]> {
  return apiFetch<Station[]>("/api/v1/stations/map/");
}

// ── Single ─────────────────────────────────────────────

export async function getStation(id: number): Promise<Station> {
  return apiFetch<Station>(`/api/v1/stations/${id}/`);
}

// ── Create ─────────────────────────────────────────────

export interface StationResult {
  ok: true;
  station: Station;
}
export interface StationError {
  ok: false;
  message: string;
}

export async function createStation(
  input: CreateStationInput,
): Promise<StationResult | StationError> {
  try {
    const station = await apiFetch<Station>("/api/v1/stations/", {
      method: "POST",
      body: input,
    });
    return { ok: true, station };
  } catch (err) {
    if (err instanceof ApiError) return { ok: false, message: err.detail };
    return { ok: false, message: "Không thể kết nối đến máy chủ." };
  }
}

// ── Update ─────────────────────────────────────────────

export async function updateStation(
  id: number,
  input: UpdateStationInput,
): Promise<StationResult | StationError> {
  try {
    const station = await apiFetch<Station>(`/api/v1/stations/${id}/`, {
      method: "PUT",
      body: input,
    });
    return { ok: true, station };
  } catch (err) {
    if (err instanceof ApiError) return { ok: false, message: err.detail };
    return { ok: false, message: "Không thể kết nối đến máy chủ." };
  }
}

// ── Delete ─────────────────────────────────────────────

export async function deleteStation(id: number): Promise<{ ok: true } | StationError> {
  try {
    await apiFetch(`/api/v1/stations/${id}/`, { method: "DELETE" });
    return { ok: true };
  } catch (err) {
    if (err instanceof ApiError) return { ok: false, message: err.detail };
    return { ok: false, message: "Không thể kết nối đến máy chủ." };
  }
}
