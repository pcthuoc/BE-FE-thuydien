# Calculation Engine — Thiết kế & Kế hoạch thực thi

## 1. Nguyên tắc hoạt động

- Engine chạy theo **Celery beat** với chu kỳ lấy từ `SiteProfile.calc_interval_minutes`
- Mỗi lần chạy tạo ra **1 batch** — toàn bộ CalculatedReading trong batch dùng cùng `measured_at = T`
- Nếu một CalculatedValue **chưa cấu hình** (thiếu sensor/bảng/source) → **bỏ qua, không tính**
- Nếu tính ra **lỗi hoặc None** (ngoài dải nội suy, thiếu dữ liệu đầu vào) → **không ghi CalculatedReading**
- Các tier tính toán độc lập nhau, lỗi 1 giá trị không ảnh hưởng các giá trị khác cùng tier

---

## 2. Tham số cấu hình từ `/project-settings/` (`SiteProfile`)

| Field | Mặc định | Dùng ở đâu trong engine |
|-------|----------|------------------------|
| `calc_interval_minutes` | 15 phút | Celery beat schedule — tần suất chạy engine |
| `delta_t_seconds` | 900s (15 phút) | `balance`: Δt trong công thức `(V(t)-V(t-1))/Δt` |
| `moving_avg_points` | 1 | `moving_avg`: số điểm N lấy trung bình Q_vao_ho |
| `negative_flow_handling` | approximate | `balance`: xử lý khi Q_vao_ho tính ra âm |

### Xử lý Q âm (`negative_flow_handling`)
- `keep` → giữ nguyên giá trị âm
- `approximate` → thay bằng CalculatedReading dương gần nhất của Q_vao_ho
- `zero` → gán = 0

### Quan hệ `calc_interval_minutes` ↔ `delta_t_seconds`
- Nên đặt **bằng nhau** để balance tính đúng khoảng cách thời gian
- Ví dụ: thiết bị gửi 15 phút/lần → đặt cả 2 = 15 phút
- Nếu calc_interval < delta_t → V_ho(t-1) có thể chính là V_ho(t) cũ → kết quả sai

---

## 2. Thứ tự tính toán (Dependency Tiers)

```
Tier 0 — Direct & Interpolation 1D từ sensor (tính song song)
├── Z_ho       direct       ← reg=1 (Z thượng lưu)
├── Z_haluu    direct       ← reg=4 (Z hạ lưu)
├── A_XTT_xa   direct       ← reg=2 (độ mở van XTT)
├── A_XTT_tt   direct       ← reg=2 (độ mở van XTT, mô phỏng)
├── Mua_1      direct       ← reg=3 (mưa tích lũy)
├── Mua_2      direct       ← reg=7 (mưa tích lũy)
├── Q_H1       interpolation← reg=5 (P_H1) → HPQ
└── Q_H2       interpolation← reg=6 (P_H2) → HPQ

Tier 1 — Phụ thuộc Tier 0 (tính song song)
├── V_ho       interpolation← Z_ho → ZV
├── Q_tran_td  interpolation← Z_ho → FFZQ (1D, Z→Q tràn tự do)
├── Q_XTT_xa   interpolation← A_XTT_xa + Z_ho → ZAQ (2D bilinear)
└── Q_XTT_tt   interpolation← A_XTT_tt + Z_ho → ZAQ (2D bilinear)

Tier 2 — Phụ thuộc Tier 0+1 (tính song song)
├── Q_phat     formula      ← Q_H1 + Q_H2
└── Q_xa       formula      ← Q_tran_td + Q_XTT_xa

Tier 3 — Phụ thuộc Tier 1+2 (tính song song, nhưng balance cần V_ho(t-1))
├── Q_vao_ho   balance      ← (V_ho(t) - V_ho(t-1)) / Δt + Q_H1 + Q_H2 + Q_XTT_xa
└── Q_haluu    formula      ← Q_phat + Q_xa

Tier 4 — Phụ thuộc Tier 3
└── Q_vao_tbt  moving_avg   ← mean(N điểm Q_vao_ho gần nhất)
```

---

## 3. Logic từng calc_method

### `direct`
```
input = SensorReading mới nhất của source_sensor trước T
result = input.real_value
input_value_1 = input.real_value
```

### `direct` — Mưa lưu vực (Mua_1, Mua_2)
```
Sensor mưa gửi giá trị tích lũy 15 phút — engine lấy thẳng:
  result        = SensorReading mới nhất.real_value  (mm tích lũy)
  input_value_1 = real_value
  input_value_2 = None

Hiển thị: từng trạm mưa riêng, không tổng hợp
Chart: trục X = thời gian (15 phút/điểm), trục Y = mm tích lũy
```

### `interpolation` 1D (FFZQ, ZV, HPQ)
```
x = SensorReading mới nhất của source_sensor
result = linear_interpolate(table, x)
input_value_1 = x
```

### `interpolation` 2D bilinear (ZAQ)
```
x = SensorReading mới nhất của source_sensor   (A - độ mở)
y = SensorReading mới nhất của secondary_sensor (Z - mực nước)
result = bilinear_interpolate(table, x, y)
input_value_1 = x (A)
input_value_2 = y (Z)
```

### `formula` (v1 + v2)
```
v1 = CalculatedReading mới nhất của source_calculated   (trong batch hiện tại hoặc trước đó)
v2 = CalculatedReading mới nhất của secondary_calculated (nếu có)
result = v1.result_value + v2.result_value (nếu v2 tồn tại)
       = v1.result_value                   (nếu v2 = None)
input_value_1 = v1.result_value
input_value_2 = v2.result_value hoặc None
```

### `balance`
```
V_t   = CalculatedReading mới nhất của V_ho trong batch hiện tại
V_t1  = CalculatedReading gần nhất của V_ho TRƯỚC batch hiện tại
Q_H1  = CalculatedReading mới nhất của Q_H1
Q_H2  = CalculatedReading mới nhất của Q_H2
Q_XTT = CalculatedReading mới nhất của Q_XTT_xa
Δt    = SiteProfile.delta_t_seconds (mặc định 900s)

result = (V_t - V_t1) / Δt + Q_H1 + Q_H2 + Q_XTT

Xử lý Q âm (theo SiteProfile.negative_flow_handling):
  - 'keep'        → giữ nguyên
  - 'approximate' → lấy CalculatedReading dương gần nhất của Q_vao_ho
  - 'zero'        → result = 0

input_value_1 = V_t
input_value_2 = V_t1
```

### `moving_avg`
```
readings = N CalculatedReading gần nhất của source_calculated (Q_vao_ho)
N = SiteProfile.moving_avg_points (mặc định 1)
result = mean(readings.result_value)
input_value_1 = readings[0].result_value (giá trị mới nhất)
input_value_2 = None
```

---

## 4. Điều kiện bỏ qua (không ghi CalculatedReading)

| Điều kiện | Hành động |
|-----------|-----------|
| `source_sensor` is None và method cần sensor | Bỏ qua, log WARNING |
| `interpolation_table` is None và method = interpolation | Bỏ qua, log WARNING |
| `source_calculated` is None và method = formula/moving_avg | Bỏ qua, log WARNING |
| SensorReading không tồn tại (chưa có dữ liệu) | Bỏ qua, log WARNING |
| Giá trị x/y nằm ngoài dải nội suy của bảng | Bỏ qua, log WARNING |
| Tính ra `NaN`, `Inf`, hoặc exception bất kỳ | Bỏ qua, log ERROR |
| V_ho(t-1) chưa có (balance lần đầu tiên) | Bỏ qua tier 3, log INFO |

---

## 5. Lưu trữ log (CalculatedReading)

```python
CalculatedReading(
    calculated_value   = cv,           # FK → CalculatedValue
    measured_at        = T,            # timestamp batch
    input_value_1      = ...,          # giá trị đầu vào 1
    input_value_2      = ...,          # giá trị đầu vào 2 (hoặc None)
    result_value       = ...,          # kết quả tính toán
    calc_method_snapshot   = cv.calc_method,
    table_version_snapshot = table.version nếu có,
    formula_snapshot       = cv.formula nếu có,
)
```

**Query chart:**
```python
CalculatedReading.objects.filter(
    calculated_value__code='Z_ho',
    measured_at__range=(start, end)
).order_by('measured_at').values('measured_at', 'result_value')
```

---

## 6. File sẽ tạo

| File | Mô tả |
|------|-------|
| `station/services/calculation_engine.py` | Core engine — toàn bộ logic tính toán |
| `station/tasks.py` (thêm task) | `run_calculation_engine` — Celery task gọi engine |
| `iot_monitor/settings.py` (cập nhật) | Đăng ký task vào `CELERY_BEAT_SCHEDULE` |

---

## 7. Trạng thái

- [x] Cấu hình CalculatedValue — **17/18 xong** (Q_vao_dubao bỏ qua)
- [x] Bảng nội suy upload — **6 bảng**
- [x] SiteProfile — delta_t, moving_avg_points, negative_flow_handling, calc_interval_minutes
- [ ] `calculation_engine.py` — **chưa build**
- [ ] Celery task + beat schedule — **chưa build**



Tier 0 — Direct từ sensor (song song)
├── Z_ho       ← reg=1
├── Z_haluu    ← reg=4
├── A_XTT_xa   ← reg=2
├── A_XTT_tt   ← reg=2
├── Mua_1      ← reg=3
├── Mua_2      ← reg=7
├── Q_H1       ← reg=5, HPQ (interpolation 1D)
└── Q_H2       ← reg=6, HPQ (interpolation 1D)

Tier 1 — Phụ thuộc Tier 0 (song song)
├── V_ho       ← Z_ho → ZV
├── Q_tran_td  ← Z_ho → FFZQ
├── Q_XTT_xa   ← A_XTT_xa + Z_ho → ZAQ
└── Q_XTT_tt   ← A_XTT_tt + Z_ho → ZAQ

Tier 2 — Phụ thuộc Tier 0+1 (song song)
├── Q_phat     ← Q_H1 + Q_H2
└── Q_xa       ← Q_tran_td + Q_XTT_xa

Tier 3 — Phụ thuộc Tier 1+2 (song song)
├── Q_haluu    ← Q_phat + Q_xa
└── Q_vao_ho   ← V_ho(t), V_ho(t-1), Q_H1, Q_H2, Q_XTT_xa [balance]

Tier 4 — Phụ thuộc Tier 3
└── Q_vao_tbt  ← Q_vao_ho [moving_avg N điểm] code đã tuân thủ này chưa