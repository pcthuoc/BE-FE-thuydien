# 04 - CORS

## Yêu cầu

Django phải cấu hình CORS để Next.js (localhost:3000) có thể gọi API.

## Cài đặt phía Django

```bash
pip install django-cors-headers
```

```python
# settings.py

INSTALLED_APPS = [
    ...
    "corsheaders",
    ...
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # phải đứng ĐẦU tiên
    "django.middleware.common.CommonMiddleware",
    ...
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",       # Next.js dev
    "https://yourdomain.com",      # Production (thêm sau)
]

# Nếu dùng cookie/session auth thì thêm:
CORS_ALLOW_CREDENTIALS = True
```

## Checklist

- [ ] `django-cors-headers` đã cài
- [ ] `corsheaders.middleware.CorsMiddleware` đứng đầu MIDDLEWARE
- [ ] `localhost:3000` có trong `CORS_ALLOWED_ORIGINS`
- [ ] Test bằng cách gọi thử từ browser — không báo CORS error

## Ghi chú

<!-- Điền vào đây sau khi cấu hình xong -->
CORS_STATUS = 
