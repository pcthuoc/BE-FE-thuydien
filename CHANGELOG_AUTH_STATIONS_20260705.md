# CHANGELOG — Auth Fix, Stations & MQTT (2026-07-05)

## Tổng quan

Phiên làm việc này fix toàn bộ lỗi xác thực 401, bổ sung REST API cho `/stations/`, sửa template Django `/stations/`, fix AlertEngine và khởi động lại MQTT.

---

## 1. FE — Auth Fixes

### 1.1 `src/lib/api.ts` — SSR Token Refresh
**Bug:** Sau khi `tryRefresh()` thành công trên server-side (SSR), request retry vẫn dùng cookie `access_token` cũ đã hết hạn. Node.js không tự update cookie jar như browser → vòng lặp 401 vĩnh viễn.

**Fix:**
- `tryRefresh()` trả `{ ok, newAccessToken? }` — extract `access_token` từ `Set-Cookie` header response (dùng `getSetCookie()` của Node 18+/undici).
- `apiFetch()` sau refresh SSR: rebuild `Cookie` header với token mới trước khi retry.
- Thêm `Content-Type: application/json` vào `tryRefresh` request.

### 1.2 `src/middleware.ts` (mới)
**Bug:** Không có auth guard → user chưa đăng nhập có thể truy cập `/dashboard/*` trực tiếp.

**Fix:** Tạo `middleware.ts` kiểm tra cookie `access_token`:
- Không có token → redirect `/auth/v1/login?next=<path>`.
- Public routes (`/auth/`, `/api/`, static files) được bypass.

### 1.3 `src/app/(main)/dashboard/layout.tsx`
**Bug:** Khi `getMe()` trả `null`, layout render thiếu user info thay vì redirect.

**Fix:** Thêm `if (!me) redirect("/auth/v1/login")` sau `getMe()`.

### 1.4 `src/app/(main)/auth/_components/login-form.tsx`
**Fix:** Sau khi đăng nhập thành công, đọc `?next=` query param để redirect về trang gốc (chống open redirect: chỉ cho phép relative path bắt đầu bằng `/`).

### 1.5 Pre-existing TS Errors
**Fix:** `Metadata` được import sai từ `"react"` thay vì `"next"` trong:
- `dashboard/layout.tsx`
- `monitor/layout.tsx`

---

## 2. FE — `src/lib/stations.ts` (mới)

Client-side API helpers cho stations CRUD, kết nối với REST API mới của BE:
- `getStations()` — danh sách
- `getStationsMap()` — chỉ trạm có tọa độ
- `createStation(input)` — tạo mới
- `updateStation(id, input)` — cập nhật
- `deleteStation(id)` — xóa

---

## 3. BE — Auth API (`station/api/auth.py`)

Không có thay đổi logic. Đã xác nhận hoạt động đúng:
- `POST /api/v1/auth/login/` → set cookie `access_token` + `refresh_token`
- `GET /api/v1/auth/me/` → user info
- `POST /api/v1/auth/refresh/` → rotate token (ROTATE_REFRESH_TOKENS=True)
- `POST /api/v1/auth/logout/` → blacklist + clear cookie

---

## 4. BE — Stations REST API (mới)

File: `station/api/stations.py`

| Method | URL | Mô tả | Auth |
|--------|-----|-------|------|
| GET | `/api/v1/stations/` | Danh sách trạm | IsAuthenticated |
| POST | `/api/v1/stations/` | Tạo trạm mới | IsAuthenticated + Engineer+ |
| GET | `/api/v1/stations/map/` | Trạm có tọa độ (bản đồ) | IsAuthenticated |
| GET | `/api/v1/stations/<id>/` | Chi tiết 1 trạm | IsAuthenticated |
| PUT | `/api/v1/stations/<id>/` | Cập nhật trạm | IsAuthenticated + Engineer+ |
| DELETE | `/api/v1/stations/<id>/` | Xóa trạm + MQTT deregister | IsAuthenticated + Engineer+ |

**Bảo mật:**
- Tất cả đều require `IsAuthenticated` (JWT cookie).
- Tạo/sửa/xóa chỉ cho role `admin`, `manager`, `engineer` — viewer bị 403.
- Response không expose `mqtt_password`, `SECRET_KEY`, thông tin nhạy cảm.

---

## 5. BE — `/stations/` Template

File: `templates/station/list_copy.html`

**Bugs đã fix:**
- **Edit button bị thiếu** — Modal edit đã có nhưng không có nút trigger. Thêm nút "Chỉnh sửa" (icon `fa-edit`) vào cột Thao tác.
- **Sensor Config button** — Thêm nút liên kết đến `/stations/<pk>/sensors/` (icon `fa-sliders-h`).
- **Edit modal thiếu fields** — Thêm `station_status`, `is_active`, `debug_mode` vào modal edit.

**Form (`station/forms.py`):** Cập nhật `StationForm` để include `station_status`, `is_active`, `debug_mode`.

Thứ tự nút trong cột Thao tác (trái → phải):
1. Edit (modal)
2. Workbench (drawer)
3. Sensor Config (link)
4. Xóa (modal xác nhận)

---

## 6. BE — AlertEngine Bug Fix

File: `station/services/alert_engine.py`

**Bug:** `select_for_update()` được gọi ngoài transaction → `[WARNING] select_for_update cannot be used outside of a transaction`.

**Fix:** Wrap queryset + evaluation trong `transaction.atomic()` cho cả `evaluate_rules_for_sensor()` và `evaluate_rules_for_calc()`.

---

## 7. Services

### MQTT Listener
- Đã khởi động: `python3 manage.py mqtt_listen`
- Kết nối: `mqtt.potecovietnam.com:1883`
- Subscribe: `station/#`
- Log: `/tmp/mqtt.log`

### Django Server
- Đã khởi động: `python3 manage.py runserver 0.0.0.0:8000`
- Log: `/tmp/django.log`

### MariaDB (Docker)
- Container: `mariadb-iot`
- Port: `localhost:3306`
- Database: `iot_monitor` / user: `iot_monitor`
- Migrations: ✅ Tất cả applied

---

## 8. Bảo mật URL

| Layer | Biện pháp |
|-------|-----------|
| FE middleware | Redirect unauthenticated → login; open redirect blocked (chỉ `/` prefix) |
| FE api.ts | HTTPS cookie, credentials: include; timeout 15s |
| BE JWT | HttpOnly + SameSite=Lax; access 15min, refresh 7 ngày, rotate + blacklist |
| BE API | `IsAuthenticated` + role check trên write operations |
| Django template | `LoginRequiredMixin` + `_can_write_station()` role check |
| CORS | Chỉ `localhost:3000` được phép credentials |

---

## Cần làm tiếp (Optional)

- [ ] Tăng `ACCESS_TOKEN_LIFETIME` lên 30 phút (hiện 15 phút khá ngắn cho UX)
- [ ] Set `SECRET_KEY` từ env var (hiện dùng `django-insecure-...`)
- [ ] `SESSION_COOKIE_SECURE=True` + `CSRF_COOKIE_SECURE=True` khi deploy HTTPS
- [ ] FE: Tạo page `/stations/` dạng Next.js (hiện vẫn là Django template)
- [ ] Trạm `XDFQW4PEYP` gửi MQTT nhưng không tồn tại trong DB → cần thêm vào hệ thống
