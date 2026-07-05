import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

/**
 * middleware.ts — Auth guard cho Next.js App Router
 *
 * - Route không có access_token cookie → redirect về /auth/v1/login
 * - Public routes (login, register) luôn được phép
 * - Không verify JWT ở đây (tránh phụ thuộc crypto nặng trong Edge);
 *   token hết hạn sẽ bị bắt bởi api.ts (refresh + retry).
 */

const PUBLIC_PREFIXES = [
  "/auth/",
  "/unauthorized",
  "/_next/",
  "/favicon.ico",
  "/sitemap.xml",
  "/robots.txt",
];

// Paths bắt đầu bằng /api/ đi qua proxy rewrites — không chặn ở đây
const API_PREFIX = "/api/";

function isPublic(pathname: string): boolean {
  if (pathname.startsWith(API_PREFIX)) return true;
  return PUBLIC_PREFIXES.some((prefix) => pathname.startsWith(prefix));
}

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  if (isPublic(pathname)) return NextResponse.next();

  const accessToken = request.cookies.get("access_token");
  if (!accessToken?.value) {
    const loginUrl = request.nextUrl.clone();
    loginUrl.pathname = "/auth/v1/login";
    // Giữ lại URL gốc để redirect sau khi login thành công
    loginUrl.searchParams.set("next", pathname);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    /*
     * Match tất cả paths trừ static files của Next.js
     */
    "/((?!_next/static|_next/image|favicon.ico).*)",
  ],
};
