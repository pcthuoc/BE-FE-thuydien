# 03 - Response Format

## Yêu cầu

Django cần thống nhất cấu trúc JSON trả về để Next.js xử lý nhất quán.

## Success — Object đơn

```json
{
  "data": {
    "id": 1,
    "name": "..."
  },
  "message": "OK"
}
```

## Success — List có phân trang (DRF mặc định)

```json
{
  "count": 100,
  "next": "http://localhost:8000/api/v1/users/?page=2",
  "previous": null,
  "results": [
    { "id": 1, "name": "..." }
  ]
}
```

## Error — 400 / 401 / 403 / 404

```json
{
  "detail": "Authentication credentials were not provided."
}
```

Hoặc validation error:
```json
{
  "field_name": ["This field is required."]
}
```

## Ghi chú

<!-- Điền vào đây sau khi xác nhận với Django -->
PAGINATION_TYPE = (page / cursor / none)
DATA_WRAPPER = (có bọc "data" không?)
