# 02 - Authentication

## Yêu cầu

Django cần xác nhận cơ chế xác thực sử dụng.

## Các lựa chọn

| Loại | Thư viện Django | Header gửi lên |
|------|----------------|----------------|
| JWT | `djangorestframework-simplejwt` | `Authorization: Bearer <access_token>` |
| Token | `rest_framework.authtoken` | `Authorization: Token <key>` |
| Session | Built-in | Cookie tự động |

## Endpoints cần Django cung cấp (JWT)

| Method | URL | Body | Response |
|--------|-----|------|----------|
| POST | `/auth/login/` | `{ username, password }` | `{ access, refresh }` |
| POST | `/auth/refresh/` | `{ refresh }` | `{ access }` |
| POST | `/auth/logout/` | `{ refresh }` | `204 No Content` |
| GET | `/auth/me/` | — | `{ id, username, email, role, avatar }` |

## Ghi chú

<!-- Điền vào đây sau khi xác nhận với Django -->
AUTH_TYPE = 
LOGIN_URL = 
REFRESH_URL = 
