# Django API - Kế hoạch kết nối

> File này dùng để ghi lại toàn bộ models, endpoints cần xây dựng bên Django  
> trước khi tích hợp vào Next.js frontend.

---

## Cấu hình chung

| Mục | Giá trị |
|-----|---------|
| Base URL | `http://localhost:8000/api/v1` |
| Auth | JWT (SimpleJWT) |
| CORS cho phép | `http://localhost:3000` |

---

## Auth

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| POST | `/auth/login/` | Đăng nhập → trả về access + refresh token |
| POST | `/auth/refresh/` | Làm mới access token |
| POST | `/auth/logout/` | Đăng xuất (blacklist token) |
| GET | `/auth/me/` | Lấy thông tin user hiện tại |

### Model: `User`
```
id, username, email, full_name, avatar, role, is_active, date_joined
```

---

## Dashboard / Default

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/dashboard/stats/` | Tổng quan số liệu (doanh thu, user, đơn hàng...) |
| GET | `/dashboard/charts/` | Dữ liệu biểu đồ theo thời gian |

---

## Users

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/users/` | Danh sách user (phân trang) |
| POST | `/users/` | Tạo user mới |
| GET | `/users/{id}/` | Chi tiết user |
| PUT | `/users/{id}/` | Cập nhật user |
| DELETE | `/users/{id}/` | Xóa user |

### Model: `UserProfile`
```
id, user (FK), avatar, phone, address, department, role
```

---

## Roles

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/roles/` | Danh sách role |
| POST | `/roles/` | Tạo role mới |
| PUT | `/roles/{id}/` | Cập nhật role |
| DELETE | `/roles/{id}/` | Xóa role |

### Model: `Role`
```
id, name, description, permissions (M2M)
```

---

## Analytics

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/analytics/overview/` | Tổng quan phân tích |
| GET | `/analytics/traffic/` | Dữ liệu traffic theo ngày/tuần/tháng |
| GET | `/analytics/conversion/` | Tỉ lệ chuyển đổi |

---

## Finance

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/finance/summary/` | Tổng quan tài chính |
| GET | `/finance/transactions/` | Danh sách giao dịch |
| POST | `/finance/transactions/` | Tạo giao dịch |

### Model: `Transaction`
```
id, type (income/expense), amount, description, category, date, created_by (FK)
```

---

## CRM

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/crm/contacts/` | Danh sách liên hệ |
| POST | `/crm/contacts/` | Tạo liên hệ |
| GET | `/crm/contacts/{id}/` | Chi tiết liên hệ |
| GET | `/crm/leads/` | Danh sách leads |
| PUT | `/crm/leads/{id}/` | Cập nhật trạng thái lead |

### Model: `Contact`
```
id, name, email, phone, company, status, assigned_to (FK), created_at
```

### Model: `Lead`
```
id, contact (FK), value, stage, probability, expected_close, notes
```

---

## Infrastructure

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/infra/servers/` | Danh sách server |
| GET | `/infra/servers/{id}/metrics/` | Metrics CPU, RAM, Disk |
| GET | `/infra/alerts/` | Danh sách cảnh báo |

### Model: `Server`
```
id, name, ip_address, status, cpu_usage, ram_usage, disk_usage, last_ping
```

---

## Ecommerce

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/ecommerce/products/` | Danh sách sản phẩm |
| POST | `/ecommerce/products/` | Tạo sản phẩm |
| GET | `/ecommerce/orders/` | Danh sách đơn hàng |
| PUT | `/ecommerce/orders/{id}/` | Cập nhật đơn hàng |

### Model: `Product`
```
id, name, sku, price, stock, category, image, is_active
```

### Model: `Order`
```
id, customer (FK), items (M2M), total, status, payment_method, created_at
```

---

## Tasks / Kanban

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/tasks/` | Danh sách task |
| POST | `/tasks/` | Tạo task |
| PATCH | `/tasks/{id}/` | Cập nhật task (kéo thả kanban) |
| DELETE | `/tasks/{id}/` | Xóa task |

### Model: `Task`
```
id, title, description, status (todo/in_progress/done), priority, assignee (FK), due_date
```

---

## Calendar

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/calendar/events/` | Danh sách sự kiện |
| POST | `/calendar/events/` | Tạo sự kiện |
| PUT | `/calendar/events/{id}/` | Cập nhật sự kiện |
| DELETE | `/calendar/events/{id}/` | Xóa sự kiện |

### Model: `Event`
```
id, title, description, start_time, end_time, color, created_by (FK), attendees (M2M)
```

---

## Mail / Notifications

### Endpoints
| Method | URL | Mô tả |
|--------|-----|-------|
| GET | `/mail/inbox/` | Hộp thư đến |
| GET | `/mail/{id}/` | Chi tiết mail |
| POST | `/mail/send/` | Gửi mail |
| GET | `/notifications/` | Danh sách thông báo |
| PATCH | `/notifications/{id}/read/` | Đánh dấu đã đọc |

---

## TODO - Cần làm

- [ ] Tạo Django project, cài `djangorestframework`, `djangorestframework-simplejwt`, `django-cors-headers`
- [ ] Cấu hình CORS cho phép `localhost:3000`
- [ ] Tạo các app tương ứng: `auth`, `users`, `dashboard`, `finance`, `crm`...
- [ ] Viết serializers cho từng model
- [ ] Setup URL routing `/api/v1/`
- [ ] Tạo file `.env.local` bên Next.js với `NEXT_PUBLIC_API_URL=http://localhost:8000`
- [ ] Thêm proxy rewrites vào `next.config.mjs`
- [ ] Tạo `src/lib/api.ts` — wrapper fetch dùng chung

---

## Ghi chú

<!-- Ghi thêm vào đây khi phát sinh -->
