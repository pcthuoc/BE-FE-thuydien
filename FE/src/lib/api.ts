// Server-side: gọi thẳng Django (có cookie forward qua next/headers)
// Browser-side: dùng URL tương đối → qua proxy Next.js rewrites → cookie set đúng domain
const SERVER_API_URL = process.env.API_URL ?? "http://localhost:8000";
const CLIENT_API_URL = process.env.NEXT_PUBLIC_API_URL ?? "";

const API_URL = typeof window === "undefined" ? SERVER_API_URL : CLIENT_API_URL;
const REQUEST_TIMEOUT_MS = 15_000; // 15 giây
const ACCESS_COOKIE_NAME = "access_token";

type ApiOptions = Omit<RequestInit, "body"> & {
  body?: unknown;
};

export class ApiError extends Error {
  constructor(
    public status: number,
    public detail: string,
  ) {
    super(detail);
    this.name = "ApiError";
  }
}

function fetchWithTimeout(url: string, options: RequestInit): Promise<Response> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  return fetch(url, { ...options, signal: controller.signal }).finally(() => clearTimeout(timer));
}

/** Lấy cookie header để forward khi gọi từ server (SSR/Server Component) */
async function getServerCookieHeader(): Promise<string> {
  if (typeof window !== "undefined") return ""; // browser — không cần
  try {
    const { cookies } = await import("next/headers");
    const store = await cookies();
    return store
      .getAll()
      .map((c) => `${c.name}=${c.value}`)
      .join("; ");
  } catch {
    return "";
  }
}

/** Parse giá trị cookie từ mảng Set-Cookie headers (SSR only) */
function extractFromSetCookie(setCookies: string[], name: string): string | null {
  for (const entry of setCookies) {
    const pair = entry.split(";")[0].trim();
    const eq = pair.indexOf("=");
    if (eq === -1) continue;
    if (pair.substring(0, eq).trim() === name) return pair.substring(eq + 1).trim();
  }
  return null;
}

/** Thay thế access_token trong cookie header string, giữ nguyên các cookie khác */
function replaceAccessToken(cookieHeader: string, newValue: string): string {
  const parts = cookieHeader
    .split(";")
    .map((p) => p.trim())
    .filter((p) => p && !p.startsWith(`${ACCESS_COOKIE_NAME}=`));
  return [`${ACCESS_COOKIE_NAME}=${newValue}`, ...parts].join("; ");
}

interface RefreshResult {
  ok: boolean;
  newAccessToken?: string; // có giá trị khi gọi từ server (SSR)
}

async function tryRefresh(cookieHeader: string): Promise<RefreshResult> {
  try {
    const res = await fetchWithTimeout(`${API_URL}/api/v1/auth/refresh/`, {
      method: "POST",
      credentials: "include",
      headers: {
        "Content-Type": "application/json",
        ...(cookieHeader ? { Cookie: cookieHeader } : {}),
      },
    });
    if (!res.ok) return { ok: false };

    // Server side: lấy access_token mới từ Set-Cookie response header
    if (typeof window === "undefined") {
      // Node 18+ (undici): getSetCookie() trả array thay vì chuỗi join bằng ', '
      type HeadersWithGetSetCookie = { getSetCookie?: () => string[] };
      const hdr = res.headers as unknown as HeadersWithGetSetCookie;
      const setCookies: string[] =
        typeof hdr.getSetCookie === "function"
          ? hdr.getSetCookie()
          : [res.headers.get("set-cookie") ?? ""].filter(Boolean);
      const newAccessToken = extractFromSetCookie(setCookies, ACCESS_COOKIE_NAME) ?? undefined;
      return { ok: true, newAccessToken };
    }

    return { ok: true };
  } catch {
    return { ok: false };
  }
}

export async function apiFetch<T = unknown>(path: string, options: ApiOptions = {}): Promise<T> {
  const { body, headers, ...rest } = options;
  const cookieHeader = await getServerCookieHeader();

  const reqHeaders: Record<string, string> = {
    "Content-Type": "application/json",
    ...(headers as Record<string, string>),
    ...(cookieHeader ? { Cookie: cookieHeader } : {}),
  };

  const res = await fetchWithTimeout(`${API_URL}${path}`, {
    ...rest,
    credentials: "include",
    headers: reqHeaders,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401) {
    // Thử refresh token một lần
    const refreshResult = await tryRefresh(cookieHeader);
    if (refreshResult.ok) {
      // SSR: rebuild Cookie header với access_token mới — Node.js không tự update cookie jar
      let retryHeaders = { ...reqHeaders };
      if (typeof window === "undefined" && refreshResult.newAccessToken) {
        retryHeaders = {
          ...reqHeaders,
          Cookie: replaceAccessToken(cookieHeader, refreshResult.newAccessToken),
        };
      }

      const retryRes = await fetchWithTimeout(`${API_URL}${path}`, {
        ...rest,
        credentials: "include",
        headers: retryHeaders,
        body: body !== undefined ? JSON.stringify(body) : undefined,
      });
      if (!retryRes.ok) {
        const err = await retryRes.json().catch(() => ({ detail: "Request failed" }));
        throw new ApiError(retryRes.status, err.detail ?? "Request failed");
      }
      if (retryRes.status === 204) return undefined as T;
      return retryRes.json() as Promise<T>;
    }
    throw new ApiError(401, "Session expired");
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new ApiError(res.status, err.detail ?? "Request failed");
  }

  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}
