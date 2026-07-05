# 01 — Authentication (Login / Logout / Me)

## Thông số kết nối cơ bản

| Thông số | Giá trị |
|----------|---------|
| Base URL (dev) | `http://localhost:8000` |
| API prefix | `/api/v1/` |
| Auth method | JWT lưu trong **HttpOnly Cookie** |
| Content-Type | `application/json` |
| Credentials | `include` (bắt buộc để cookie được gửi kèm) |

---

## 0. Thông tin dự án (public — không cần login)

```
GET /api/v1/app-info/
```

### Response — 200 OK

```json
{
  "project_name": "Thủy điện Nậm Xây Luông 3",
  "domain": "localhost:8000",
  "turbine_count": 2,
  "nwl": 970.0,
  "dwl": 942.0
}
```

> Dùng để hiển thị tên dự án trên màn hình login / header — gọi khi app khởi động, không cần auth.

---

## 1. Đăng nhập

```
POST /api/v1/auth/login/
```

### Request body

```json
{
  "username": "admin",
  "password": "yourpassword",
  "remember_me": true
}
```

> `remember_me` (boolean, mặc định `true`):
> - `true` → refresh cookie tồn tại **7 ngày** (persistent, dù đóng browser)
> - `false` → refresh cookie là **session cookie** — tự xóa khi đóng tab/browser

### Response — 200 OK

```json
{
  "detail": "Login successful",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "display_name": "Quản trị viên",
    "role": "admin"
  }
}
```

> **Token KHÔNG nằm trong body** — server set tự động qua `Set-Cookie`:
> - `access_token` — HttpOnly, SameSite=Lax, hết hạn sau **15 phút**
> - `refresh_token` — HttpOnly, SameSite=Lax, Path=`/api/v1/auth/refresh/`, hết hạn sau **7 ngày**

### Response — 400 Bad Request

```json
{
  "detail": "Invalid credentials"
}
```

---

## 2. Lấy thông tin user hiện tại

```
GET /api/v1/auth/me/
```

> Cookie `access_token` được gửi tự động (không cần set header).

### Response — 200 OK

```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "display_name": "Quản trị viên",
  "role": "admin",
  "phone": "",
  "organization": ""
}
```

### Response — 401 Unauthorized

```json
{
  "detail": "Authentication credentials were not provided."
}
```

---

## 3. Refresh token

```
POST /api/v1/auth/refresh/
```

> Gọi khi `access_token` hết hạn (nhận 401). `refresh_token` cookie tự đính kèm.  
> Không cần body.

### Response — 200 OK

```json
{
  "detail": "Token refreshed"
}
```

> Server set lại cookie `access_token` mới.

### Response — 401 Unauthorized (refresh token hết hạn)

```json
{
  "detail": "Token is invalid or expired"
}
```

> → FE redirect về trang login.

---

## 4. Đăng xuất

```
POST /api/v1/auth/logout/
```

> Không cần body. Server sẽ blacklist refresh token và clear cả 2 cookies.

### Response — 200 OK

```json
{
  "detail": "Logged out successfully"
}
```

---

## Cấu hình phía Next.js (fetch / axios)

### Fetch

```js
const res = await fetch('http://localhost:8000/api/v1/auth/login/', {
  method: 'POST',
  credentials: 'include',          // bắt buộc để nhận + gửi cookie
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username, password }),
})
```

### Axios (global)

```js
// lib/axios.js
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000',
  withCredentials: true,            // bắt buộc
})

export default api
```

---

## Danh sách Role

| Role | Mô tả |
|------|-------|
| `admin` | Quản trị viên |
| `manager` | Quản lý nhà máy |
| `engineer` | Kỹ sư vận hành |
| `operator` | Nhân viên vận hành |
| `viewer` | Người xem |

---

## CORS — Yêu cầu phía Django

Django phải được cấu hình:
- `CORS_ALLOWED_ORIGINS = ["http://localhost:3000"]`
- `CORS_ALLOW_CREDENTIALS = True`
- Middleware `CorsMiddleware` đứng **đầu tiên** trong `MIDDLEWARE`

---

## Trạng thái backend

| Endpoint | Trạng thái |
|----------|------------|
| `GET /api/v1/app-info/` | ✅ Hoàn thành |
| `POST /api/v1/auth/login/` | ✅ Hoàn thành |
| `GET /api/v1/auth/me/` | ✅ Hoàn thành |
| `POST /api/v1/auth/refresh/` | ✅ Hoàn thành |
| `POST /api/v1/auth/logout/` | ✅ Hoàn thành |
