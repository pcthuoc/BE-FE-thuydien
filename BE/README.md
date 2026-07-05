# thuydien

## Lệnh khởi động

```bash
celery -A iot_monitor worker -l info
celery -A iot_monitor beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
python3 manage.py mqtt_listen --skip-acl
```

---

## Phân tích mô hình dự báo Q_vào_hồ

### 1. Phương trình cân bằng hồ (tính ngược — đo được)

```
Q_vào_hồ(t) = [V(t) - V(t-1)] / Δt + Q_H1 + Q_H2 + Q_XTT_xả
```

- `Q_H1, Q_H2`: lưu lượng phát điện tổ máy 1 và 2 (dòng ra)
- `Q_XTT_xả`: lưu lượng xả đập tràn hoặc xả đáy
- `ΔV/Δt`: tốc độ thay đổi dung tích hồ

**Lưu ý**: Q_phát là số hạng cộng (dòng ra), không làm Q_vào giảm về mặt vật lý.

Kết quả Q_vào âm xảy ra khi `ΔV/Δt` âm lớn hơn tổng Q_ra, tức hồ tụt nhanh hơn lượng xả được ghi nhận.
Nguyên nhân thực tế phổ biến nhất: **khi phát điện mạnh, Z giảm nhanh** → nếu sensor Z có sai số nhỏ hoặc
bảng ZV không chính xác ở vùng đó → ΔV tính ra sai lệch lớn → Q_vào âm.
Không phải thấm ngầm (thấm ngầm rất chậm), mà là **lưu lượng tự nhiên đến không bù được tốc độ rút nước
của tua-bin kết hợp sai số đo Z**.

### 2. Q_vào_dubao — mô hình dự báo

```
Q_vào_dubao(t+h) = f_routing(Q_thuongluu_now, τ_travel)
                 + f_rainfall(Rain_forecast, CN, τ_c)
                 + Baseflow(t)
```

| Thành phần | Input | Phương pháp | Kết quả |
|---|---|---|---|
| Routing sóng lũ | Q_thuongluu hiện tại (sensor FM6A91F8KG) | Muskingum (K, X) | Q sóng lũ truyền xuống |
| Mưa → dòng chảy | Mưa dự báo (Meteoblue) | SCS-CN | Runoff trực tiếp vào hồ |
| Baseflow | V_hồ, thời gian khô | Hàm mũ suy giảm | Dòng ngầm ổn định |

**SCS-CN:**
```
Q_r = (P - 0.2S)² / (P + 0.8S)
S = 25400/CN - 254
```

- `CN`: Curve Number lưu vực (tra bảng đất/thảm phủ)
- `τ_c`: thời gian tập trung lưu vực (3–8 giờ vùng núi)
- `A`: diện tích lưu vực (m²), để chuyển mưa mm → Q m³/s

### 3. Q_phát điện — KHÔNG phải input dự báo Q_vào

Q_phát ảnh hưởng đến **V tương lai**, không ảnh hưởng Q_vào tương lai:

```
V(t+1) = V(t) + [Q_vào_dubao - Q_phát_kế_hoạch - Q_xả_đập] × Δt
```

**Ngoại lệ hệ thống bậc thang**: Nếu có nhà máy thủy điện upstream, khi nhà máy trên
dừng phát → Q_thuongluu giảm mạnh → Q_vào hồ bậc dưới giảm theo. Lịch vận hành
nhà máy upstream phải là input bắt buộc.

| Trường hợp | Q_vào_dubao |
|---|---|
| Nhà máy trên chạy full | Q_dubao ≈ Q_phát_trên + Runoff |
| Nhà máy trên dừng đột ngột | Q_dubao giảm mạnh, chỉ còn Runoff + baseflow |
| Mưa to + nhà máy trên cũng xả | Q_dubao tăng cộng hưởng → nguy cơ lũ lớn |

### 4. Thông số vận hành nhà máy — dùng để tính V_dubao, không dùng cho Q_vào_dubao

| Thông số | Giá trị | Dùng ở đâu |
|---|---|---|
| Mực nước ban đầu | 965.324 m | Z → tra ZV → V_hồ |
| Mực nước hạ lưu | 805.759 m | Cột nước H = Z_TL - Z_HL |
| Lưu lượng xả đập (Q_XTT) | 0.502 m³/s | Phương trình cân bằng |
| Đỉnh đập | 977 m | Ngưỡng tràn khẩn cấp |
| DFWL | 974 m | Mực nước lũ thiết kế |
| NWL | 970 m | Mực nước dâng bình thường |
| DWL | 942 m | Mực nước chết (dừng phát) |
| Công suất định mức | 12 MW | Tính Q_phát từ P |
| Công suất vượt tải | 13.2 MW | = 12 × 1.1 (hệ số vượt tải) |
| Q_max tua-bin | 5 m³/s / tổ | Validate Q_phát ≤ 10 m³/s |
| Số tổ máy | 2 | |

**Tính Q_phát từ P đo được:**
```
H = Z_TL - Z_HL
Q_phát = P × 10³ / (9.81 × η × H)    # η ≈ 0.9
```

### 5. Tra bảng ZV ngược: V → Z_hồ

Dùng trong dự báo: sau khi tích phân Q_vào_dubao ra V_dubao, cần tra ngược ra Z_dubao.

```python
import numpy as np

def V_to_Z(V_target, zv_table):
    """
    zv_table: list of (Z, V) sorted by Z ascending
    Bảng ZV đơn điệu tăng → inverse duy nhất
    """
    zs = [row[0] for row in zv_table]
    vs = [row[1] for row in zv_table]
    return float(np.interp(V_target, vs, zs))
```

Flow dự báo đầy đủ:
```
Q_vào_dubao
    → tích phân theo Δt → V_dubao
    → tra ZV ngược → Z_dubao
    → so sánh với NWL/DFWL/DWL → cảnh báo vận hành
```

### 6. Phân biệt 2 bài toán

| Bài toán | Input cần |
|---|---|
| **Dự báo Q_vào** | Mưa dự báo, Q_thuongluu, diện tích lưu vực A, hệ số CN |
| **Dự báo Z/V hồ tương lai** | Q_vào_dubao + Q_phát kế hoạch, Q_xả, bảng ZV |

### 7. Xử lý kết quả Q_vào âm

```python
Q_vao = delta_V / delta_t + Q_phat + Q_XTT

if Q_vao < -5:   # ngưỡng cảnh báo (m³/s)
    # flag WARNING: sai số đo lớn hoặc có dòng chảy ẩn
    # không dùng Q_vao này làm input cho mô hình dự báo
```

---

## Trạm thực tế (NXL3)

| device_id | Tên trạm | Vai trò |
|---|---|---|
| FM6A91F8KG | THUONGLUU | Đo Q_thuongluu (A5=Z, E1=H_cửaxả, TCP V1 tại 192.168.0.100:502) |
| C5ZSY4GA0P | NHAMAY | Đo P_H1, Q_H1, P_H2, Q_H2 (TCP V1-V4 tại 192.168.3.254:5000) |
| IHMLFWTN3Q | DOMUA01 | Đo mưa lưu vực (DI1=Domua01) |

---

## Giao diện hỗ trợ quyết định vận hành

### Tổng quan 3 thành phần UI

#### 1. Cài đặt lượng nước về hồ (2 mode)
```
├─ "Theo cài đặt" → operator nhập tay Q_vào (m³/s)
└─ "Theo dự báo"  → precipitation_avg (Meteoblue) → SCS-CN → Q_vào_dubao
```

#### 2. Cài đặt lịch chạy máy (3 mode)
```
├─ "Chạy theo lịch"             → operator tự nhập bảng lịch
├─ "Chạy theo chu kỳ hàng ngày" → lịch lặp lại hàng ngày
└─ "Chạy theo khuyến nghị"      → engine tự sinh lịch (readonly, có thể override)
```

#### 3. Bảng Lịch chạy máy
```
Giờ bắt đầu | Giờ kết thúc | P_H1 (MW) | P_H2 (MW) | P_H3 (MW)
→ Nguồn từ mode ở Thành phần 2
→ source = 'system' (khuyến nghị) | 'operator' (tự nhập)
```

---

### Kịch bản 1 — Theo khuyến nghị hệ thống

```
INPUT:
  - Thời gian tính toán: horizon (1h, 2h, 6h,...)
  - Lượng nước về hồ: "Theo dự báo" → Q_vào_dubao
  - Kịch bản: mùa lũ / mùa khô / bình thường

ENGINE:
  V(t+h) = V(t) + [Q_vào - Q_phát - Q_xả] × Δt
  → Z(t+h) = tra ZV ngược
  → So với NWL/DFWL/DWL → sinh lịch tổ máy khuyến nghị

OUTPUT:
  Bảng lịch giờ-công suất (source='system')
  Cảnh báo nếu Z_dubao vượt ngưỡng

Operator → Áp dụng nguyên hoặc chỉnh sửa từng dòng
```

### Kịch bản 2 — Tùy chỉnh thủ công

```
INPUT:
  - Lượng nước về hồ: "Theo cài đặt" → operator nhập Q_vào (m³/s)
  - Lịch chạy máy: operator nhập từng dòng (source='operator')

ENGINE (validate only):
  Chạy mô phỏng với lịch đó
  → Cảnh báo nếu Z vượt DFWL hoặc xuống dưới DWL

OUTPUT:
  Đồ thị Z dự báo theo lịch đã nhập
  Cảnh báo vi phạm ngưỡng
```

---

### Logic sinh khuyến nghị lịch tổ máy

**Cách 1 — Rule-based theo ngưỡng Z (ưu tiên an toàn)**
```
if Z_dubao > DFWL - 0.5m → phát full load (Q_max cả 2 tổ) + mở tràn
if Z_dubao > NWL + 0.5m  → phát full load
if DWL + 2m < Z < NWL    → phát bình thường (Target tracking)
if Z_dubao < DWL + 2m    → giảm tải hoặc dừng tổ
```

**Cách 2 — Target tracking (giữ Z ≈ NWL)**
```
Q_phát_ideal(t) = Q_vào(t) - (V_NWL - V(t)) / Δt
P_ideal = Q_phát_ideal × 9.81 × η × H / 1000   (MW)
→ clip vào [P_min, P_max]
```

**Phân bổ công suất cho từng tổ:**
```
if Q_total <= Q_max_1_to:    chạy 1 tổ full, tổ còn lại dừng
if Q_total > Q_max_1_to:     chia đều 2 tổ (P_H1 = P_H2 = P_total/2)
```

---

### Tổ máy — đã được định nghĩa trong hệ thống tính toán

Số tổ máy, tên và cách tính **không hardcode** vào model kế hoạch. Chúng đã tồn tại trong:

| Đã có | Loại | Ý nghĩa |
|---|---|---|
| `P_H1`, `P_H2` | TCP sensor (V1, V3 — station NHAMAY) | Công suất đang phát **thực tế** (MW) |
| `Q_H1`, `Q_H2` | CalculatedValue (interpolation từ P) | Lưu lượng qua tua-bin **thực tế** |
| `Q_phat` | CalculatedValue (sum Q_H1 + Q_H2) | Tổng lưu lượng phát **thực tế** |

Khi engine sinh khuyến nghị lịch, nó đọc CV để biết có bao nhiêu tổ và dùng code của CV làm key:
```python
# engine đọc CV → sinh power_plan theo code CV thực tế
power_plan = {"Q_H1": 4.5, "Q_H2": 4.5}   # m³/s, khớp với CalculatedValue.code
```

Nhà máy khác có 1 tổ hoặc 3 tổ → chỉ cần cấu hình CV tương ứng, không đổi model.

---

### Model database cần tạo

| Model | Vai trò |
|---|---|
| `ReservoirSimPlan` | Header 1 phiên lập kế hoạch (q_inflow_mode, schedule_mode, horizon_hours, result_json) |
| `OperationScheduleEntry` | Từng dòng lịch (start_time, end_time, power_plan JSON, source) |
| `OperationLog` | Thao tác thực tế đã thực hiện (đối chiếu với plan) |

```
ReservoirSimPlan
  ├─ station (FK)
  ├─ scenario_type = 'recommended' | 'manual'
  ├─ q_inflow_mode = 'forecast' | 'manual'
  ├─ q_inflow_value (Decimal, nếu manual)
  ├─ schedule_mode = 'manual' | 'cycle' | 'recommended'
  ├─ horizon_hours (Int)
  ├─ result_json [{t, V, Z, Q_vao, Q_phat, warning}]
  ├─ created_by (FK User)
  └─ apply_from (DateTimeField)

OperationScheduleEntry
  ├─ plan (FK ReservoirSimPlan)
  ├─ start_time, end_time
  ├─ power_plan = JSONField          ← {"Q_H1": 4.5, "Q_H2": 4.5}  (m³/s)
  │   key = CalculatedValue.code     ← linh hoạt theo số tổ máy thực tế
  └─ source = 'system' | 'operator'

OperationLog
  ├─ plan (FK ReservoirSimPlan)
  ├─ action_text (TextField)
  ├─ action_at (DateTimeField)
  └─ action_by (FK User)
```


---

## Model dự báo hồ chứa — Thiết kế cuối (ForecastRun + ForecastStepState)

### Bài toán

> Với mực nước hồ hiện tại và dự báo mưa — nếu vận hành theo công suất X — mực nước hồ sẽ thế nào trong 24–72h tới?

### Độ phân giải thời gian: **5 phút/bước**

| Phạm vi | Số bước |
|---|---|
| 24h | 24 × 12 = 288 bước |
| 72h | 72 × 12 = 864 bước |

Meteoblue cung cấp mưa theo giờ → phân phối đều xuống 5 phút:
```
precip_5min = precip_hour_mm / 12
```

Người dùng nhập `p_plan_mw` theo giờ → engine áp dụng đều cho 12 bước trong giờ đó.

---

### `ForecastRun` — 1 phiên dự báo

| Field | Type | Ghi chú |
|---|---|---|
| `station` | FK Station | |
| `run_type` | CharField | `'auto'` (Celery) \| `'scenario'` (người dùng tạo) |
| `start_at` | DateTimeField | Thời điểm bắt đầu, làm tròn 5 phút |
| `duration_hours` | PositiveInt | 24 hoặc 72 |
| `z_initial` | Decimal(8,3) | Z_hồ lúc `start_at`, lấy từ CalculatedReading |
| `p_assumption_mw` | Decimal(8,2) | Công suất giả định mặc định = SiteProfile.p_rated |
| `status` | CharField | `'pending'` \| `'done'` \| `'error'` |
| `created_by` | FK User null | null nếu Celery tự chạy |
| `created_at` | auto | |
| `note` | TextField blank | |

---

### `ForecastStepState` — Trạng thái từng bước 5 phút

| Field | Type | Ghi chú |
|---|---|---|
| `run` | FK ForecastRun | related_name='steps' |
| `step` | PositiveSmallInt | 0, 1, 2 … 287 (24h) hoặc 863 (72h) |
| `dt` | DateTimeField | = start_at + timedelta(minutes=5×step) |
| `precip_mm` | Decimal(6,3) null | Mưa trong bước này (mm), từ giờ/12 |
| `q_inflow` | Decimal(8,3) null | Q vào hồ (m³/s) — tính bằng SCS-CN với Δt=300s |
| `p_plan_mw` | Decimal(8,2) null | Override công suất bước này; null → dùng `run.p_assumption_mw` |
| `q_turb` | Decimal(8,3) null | q_from_power(p_eff, Z_prev) — kết quả engine |
| `q_spill` | Decimal(8,3) | Xả tràn (default=0); tự tính khi Z > NWL |
| `v_predicted` | Decimal(14,3) null | Dung tích hồ (m³), precision cao vì Δt nhỏ |
| `z_predicted` | Decimal(8,3) null | Mực nước hồ (m) — ZV_inverse(V) |

```python
class Meta:
    unique_together = ('run', 'step')
```

---

### Engine tính toán (Δt = 300s)

```python
for t in range(total_steps):
    hour_idx      = (t * 5) // 60
    precip_5min   = precip_hourly[hour_idx] / 12          # mm
    q_inflow[t]   = scs_cn(precip_5min, dt=300, area, CN) # m³/s
    p_eff         = p_plan_override[t] or run.p_assumption_mw
    q_turb[t]     = profile.q_from_power(p_eff, Z[t-1])
    q_spill[t]    = compute_spill(Z[t-1], profile)         # 0 nếu chưa tràn
    V[t]          = V[t-1] + (q_inflow[t] - q_turb[t] - q_spill[t]) * 300
    Z[t]          = zv_inverse(V[t])                        # nội suy bảng ZV
```

---

### Tại sao KHÔNG cần OperationLog riêng

Dữ liệu thực tế đã có trong `CalculatedReading` (P_phat, Q_phát, Z_ho...).
So sánh kế hoạch vs thực tế = query `CalculatedReading` trong khoảng `[start_at, start_at + duration]`.

---

### Dữ liệu thời tiết (đã có)

```python
# Truy cập mưa trung bình theo giờ
w = WeatherForecast.objects.filter(zone=zone, forecast_date=today).first()
w.precipitation_avg        # [0.9, 1.0, 1.0, ...] mm/giờ — 24 phần tử
w.precip_avg_at(6)         # mm tại giờ 6h
sum(w.precipitation_avg)   # tổng mưa cả ngày
```

