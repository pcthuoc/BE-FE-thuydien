# FE Docs — Tài liệu API cho Next.js Frontend

Thư mục này chứa spec API cho từng nhóm chức năng.  
**Backend đọc file này để biết FE cần gì — FE đọc để biết backend trả gì.**

## Danh sách

| File | Nội dung | Trạng thái |
|------|----------|------------|
| [01-auth-login.md](01-auth-login.md) | Login, Logout, Me, Refresh token | ✅ Hoàn thành |
| [02-monitor-map.md](02-monitor-map.md) | Bản đồ trạm (`/monitor/map/`) | ✅ Hoàn thành |

## Quy ước chung

- Base URL dev: `http://localhost:8000`
- API prefix: `/api/v1/`
- Auth: **JWT trong HttpOnly Cookie** (không dùng localStorage)
- Mọi request FE cần set `credentials: 'include'` (fetch) hoặc `withCredentials: true` (axios)
- Response lỗi luôn có field `detail`
