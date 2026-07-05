# AI Development Changelog & Rules

## Rules for AI Assistant

1. **Mỗi lần chỉnh sửa code phải tạo commit message** bằng tiếng Anh, format: `type: short description`
   - `feat:` — tính năng mới
   - `fix:` — sửa lỗi
   - `refactor:` — tái cấu trúc, không thay đổi logic
   - `docs:` — thay đổi tài liệu
   - `chore:` — cập nhật config, dependencies

2. **Trước khi sửa file phải đọc hiểu context** — không đoán mò.

3. **Sau khi sửa xong phải kiểm tra lỗi** (get_errors).

4. **Ghi lại mỗi thay đổi vào file này** theo format bên dưới.

5. **Không tự ý refactor hay thêm feature** ngoài yêu cầu.

---

## Changelog

### 2026-04-09

#### `feat: auto-create sensor config from firmware + notify on duplicate constraint error`

**Files changed:** `mqtt_service/listener.py`

**Mô tả:**
- Thêm `_get_model_for_group()` — map group name → model class, dùng chung cho find và create.
- Thêm `_create_sensor()` — tự tạo sensor config mới khi firmware báo config mà DB chưa có.
  - Fixed groups (analog, encoder, di): tạo với station + channel_code.
  - Dynamic groups (rs485_1/2, tcp, iec62056): tạo với hardware fields từ firmware, channel_code V1..Vn do firmware gửi hoặc model tự auto-assign.
  - Sensor mới tạo có `is_active=False` (default).
- Khi tạo sensor lỗi (VD: trùng unique constraint slave_id/register_address), tạo `Notification` level `warning` để admin biết.
- Refactor `_find_sensor()` — đơn giản hóa, chỉ tìm theo `channel_code` (V1..Vn là ID duy nhất).
- Cập nhật `_handle_config()` — gọi `_create_sensor()` khi sensor chưa tồn tại thay vì bỏ qua.

#### `fix: change unique constraint to channel_code, allow duplicate hardware params with warning`

**Files changed:** `station/models/sensor.py`, `mqtt_service/listener.py`, `station/migrations/0023_change_unique_to_channel_code.py`

**Mô tả:**
- Đổi `unique_together` từ `(station, slave_id, function_code, register_address)` sang `(station, channel_code)` cho RS485Bus1/2, ModbusTCP, IEC62056.
- Cho phép tạo sensor dù trùng hardware params (slave_id, register, obis_code...).
- Thêm `_check_duplicate_hardware()` — sau khi tạo sensor, kiểm tra trùng → tạo Notification cảnh báo cho admin biết sensor nào trùng với sensor nào.
- Bỏ logic tìm sensor theo unique constraint, chỉ tìm theo `channel_code` (V1..Vn).

#### `feat: add FC, data_type, byte_order, word_order to modbus UI and MQTT sync`

**Files changed:** `templates/station/workbench_partials/modbus-card.html`, `templates/station/workbench_partials/tcp-card.html`, `station/views/sensor.py`, `mqtt_service/config_publisher.py`, `mqtt_service/listener.py`

**Mô tả:**
- Thêm dropdown FC (03/04), Data Type, Byte Order, Word Order vào workbench UI cho cả RS485 và TCP card.
- Cập nhật `_save_modbus()` và `_save_tcp()` trong views để lưu các field mới.
- Thêm `word_order` vào payload gửi xuống firmware trong `config_publisher.py`.
- Thêm `word_order` vào HARDWARE_FIELDS và `_create_sensor()` trong `listener.py` để nhận từ firmware.
