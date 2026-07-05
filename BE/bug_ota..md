# OTA Checksum Mismatch — Phân tích & Hướng xử lý

## Triệu chứng

OTA download đến 90–99% rồi fail với lỗi `Checksum mismatch`:

```
{"ota_status": "failed", "ota_progress": 99, "ota_error": "Checksum mismatch"}
```

---

## Nguyên nhân

### 1. ESP-IDF nhúng timestamp vào binary (khả năng cao nhất)

ESP-IDF tự động ghi `__DATE__` và `__TIME__` vào cấu trúc `esp_app_desc_t` bên trong mỗi file `.bin`. Điều này có nghĩa là **mỗi lần compile sẽ tạo ra file `.bin` có SHA256 khác nhau, dù code hoàn toàn giống nhau**.

Nếu luồng deploy là:
1. Build → tính SHA256 → ghi vào database/config server
2. Sau đó rebuild lại (vì lý do gì đó) → upload file `.bin` mới lên server
3. Gửi MQTT `ota_update` với checksum cũ

→ SHA256 của file đang được serve **không còn khớp** với checksum đã ghi → luôn fail ở bước verify.

### 2. Checksum không được đồng bộ với file đang serve

Trong `src/mqtt_client.cpp`, checksum nhận trực tiếp từ MQTT payload:

```cpp
const char* url      = doc["url"];
const char* checksum = doc["checksum"];
ota_start(String(url), checksum ? String(checksum) : "");
```

Server phải đảm bảo trường `checksum` luôn là SHA256 của **chính xác file `.bin`** đang được host tại `url` đó. Nếu file được cập nhật mà quên cập nhật `checksum` → fail.

### 3. Race condition (bug phụ, không gây lỗi này)

`_url` và `_checksum` là static globals được set trong `ota_start()` (chạy ở main loop), nhưng được đọc trong `performOTA()` chạy ở FreeRTOS task riêng (`ota_task`). Không có mutex bảo vệ. Trong điều kiện bình thường không gây vấn đề, nhưng là điểm cần lưu ý.

---

## Cách xác nhận nguyên nhân

Tính SHA256 của file `.bin` đang được host trên server, so sánh với `checksum` đang gửi trong MQTT:

```bash
# Linux / Mac
sha256sum firmware.bin

# PowerShell (Windows)
Get-FileHash firmware.bin -Algorithm SHA256
```

Nếu hai giá trị **không khớp** → đây chính xác là nguyên nhân.

---

## Fix

### Fix ngắn hạn — Thêm log chi tiết để debug

Sửa `src/ota_update.cpp` để publish hash thực tế lên MQTT khi fail, giúp so sánh ngay trên server:

```cpp
// Hiện tại (dòng ~178):
if (_checksum.length() > 0 && !_checksum.equalsIgnoreCase(String(computed))) {
    Update.abort();
    publishProgress("failed", 99, "Checksum mismatch");
    ...
}

// Sửa thành:
if (_checksum.length() > 0 && !_checksum.equalsIgnoreCase(String(computed))) {
    Update.abort();
    String errMsg = "Checksum mismatch: computed=" + String(computed)
                  + " expected=" + _checksum;
    publishProgress("failed", 99, errMsg.c_str());
    ...
}
```

Sau đó nhìn vào MQTT log sẽ thấy cả hai hash, dễ so sánh ngay.

### Fix dài hạn — Pipeline deploy đúng

Đảm bảo quy trình phía server luôn theo thứ tự:

```
1. Build firmware → ra firmware.bin
2. Tính SHA256 của firmware.bin vừa build
3. Upload firmware.bin lên storage server
4. Ghi checksum (bước 2) vào database/config
5. Khi gửi lệnh OTA qua MQTT: lấy checksum từ database → gửi kèm url
```

**Không bao giờ** tính checksum trước rồi mới upload file, hoặc rebuild rồi upload mà không cập nhật checksum.

### Fix tùy chọn — Bỏ qua checksum nếu không cần

Nếu kênh phân phối đã đảm bảo tính toàn vẹn (HTTPS), có thể gửi lệnh OTA mà không kèm `checksum`:

```json
{
  "cmd": "ota_update",
  "url": "https://your-server/firmware.bin"
}
```

Code hiện tại đã hỗ trợ: nếu `checksum` rỗng thì bỏ qua bước verify (`_checksum.length() > 0`).

---

## Tóm tắt

| Nguyên nhân | Khả năng | Cách kiểm tra |
|---|---|---|
| Checksum không đồng bộ với file serve | **Cao nhất** | So sánh `sha256sum firmware.bin` với checksum trong MQTT |
| Rebuild lại binary mà không cập nhật checksum | **Cao** | Xem thời gian file trên server vs thời gian tính checksum |
| Race condition `_url`/`_checksum` | Thấp | Không liên quan đến lỗi này |
