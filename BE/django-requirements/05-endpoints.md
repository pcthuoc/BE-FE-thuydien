# 05 - API Endpoints từng màn hình

## Yêu cầu

Django cung cấp danh sách endpoint + response mẫu cho từng màn hình.  
Mình sẽ code Next.js theo đúng cấu trúc này.

---

## Cách điền

Với mỗi endpoint, cung cấp:
1. Method + URL
2. Body gửi lên (nếu có)
3. Response JSON mẫu

---

## Dashboard / Default

```
GET /dashboard/stats/
Response:
{
  ...
}
```

---

## Users

```
GET /users/
Response:
{
  ...
}

POST /users/
Body: { ... }
Response: { ... }
```

---

## Finance

```
GET /finance/summary/
Response:
{
  ...
}
```

---

## CRM

```
GET /crm/contacts/
Response:
{
  ...
}
```

---

## Infrastructure

```
GET /infra/servers/
Response:
{
  ...
}
```

---

## Ecommerce

```
GET /ecommerce/products/
Response:
{
  ...
}
```

---

## Tasks / Kanban

```
GET /tasks/
Response:
{
  ...
}
```

---

## Analytics

```
GET /analytics/overview/
Response:
{
  ...
}
```

---

## Ghi chú

<!-- Paste response mẫu thực tế từ Django vào đây -->
