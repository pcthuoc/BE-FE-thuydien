import { apiFetch, ApiError } from "@/lib/api";

export interface AppInfo {
  project_name: string;
  domain: string;
  turbine_count: number;
  nwl: number;
  dwl: number;
}

export interface AuthUser {
  id: number;
  username: string;
  email: string;
  display_name: string;
  role: "admin" | "manager" | "engineer" | "operator" | "viewer";
  phone?: string;
  organization?: string;
}

export interface LoginResult {
  ok: true;
  user: AuthUser;
}

export interface LoginError {
  ok: false;
  message: string;
}

export async function login(
  username: string,
  password: string,
  rememberMe = true,
): Promise<LoginResult | LoginError> {
  try {
    const data = await apiFetch<{ detail: string; user: AuthUser }>("/api/v1/auth/login/", {
      method: "POST",
      body: { username, password, remember_me: rememberMe },
    });
    return { ok: true, user: data.user };
  } catch (err) {
    if (err instanceof ApiError) {
      // Normalize: không lộ chi tiết lỗi server (tránh user enumeration)
      const isCredentialError = err.status === 400 || err.status === 401 || err.status === 403;
      return { ok: false, message: isCredentialError ? "Tên đăng nhập hoặc mật khẩu không đúng." : "Không thể kết nối đến máy chủ." };
    }
    return { ok: false, message: "Không thể kết nối đến máy chủ." };
  }
}

export async function logout(): Promise<void> {
  await apiFetch("/api/v1/auth/logout/", { method: "POST" }).catch(() => {});
}

export async function getMe(): Promise<AuthUser | null> {
  try {
    return await apiFetch<AuthUser>("/api/v1/auth/me/");
  } catch {
    return null;
  }
}

export async function getAppInfo(): Promise<AppInfo | null> {
  try {
    return await apiFetch<AppInfo>("/api/v1/app-info/");
  } catch {
    return null;
  }
}
