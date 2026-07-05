# Đặc tả nghiệp vụ tính toán (Calculated Values)

> Tài liệu phân tích từng nhóm giá trị tính toán, xác định calc_method, nguồn sensor, bảng nội suy.
> **Cập nhật 17/04/2026** — Toàn bộ cấu hình đã xác nhận thực tế với trạm mô phỏng 14ZL9BZG2H.
> Engine thực thi sẽ được build tiếp theo.

---

## Trạng thái cấu hình thực tế (trạm mô phỏng 14ZL9BZG2H)

### Sensor Modbus TCP đang active
| Reg | Tên | Đơn vị | Dùng cho |
|-----|-----|---------|----------|
| 1 | Đo mực nước thượng lưu | m | Z_ho, V_ho, Q_tran_td, Q_XTT_xa(s2), Q_XTT_tt(s2) |
| 2 | Đo độ mở van xả | — | A_XTT_xa, Q_XTT_xa, A_XTT_tt, Q_XTT_tt |
| 3 | Đo lượng mưa 01 | mm | Mua_1 |
| 4 | Đo mực nước hạ lưu | m | Z_haluu |
| 5 | Công suất tổ máy 1 | MW | Q_H1 |
| 6 | Công suất tổ máy 2 | MW | Q_H2 |
| 7 | Đo lượng mưa 02 | mm | Mua_2 |

### Bảng nội suy đang active
| ID | Loại | Version | Dùng cho |
|----|------|---------|----------|
| 4 | HPQ | ver1 | Q_H1, Q_H2 |
| 5 | ZV | ver1 | V_ho |
| 6 | FFZQ | ver1 | Q_tran_td (Z→Q, tràn tự do 1D) |
| 7 | ZAQ | ver1_XTT | Q_XTT_xa, Q_XTT_tt |
| 2 | ZAQ | ver3_XTT_KH gửi MNC-973.25 | (dự phòng theo thời kỳ) |
| 3 | ZAQ | ver2_XTT_KH gửi MNC-MNDBT | (dự phòng theo thời kỳ) |

### Cấu hình CalculatedValue đã xác nhận
| Code | Method | Sensor1 | Sensor2 | Bảng | SrcCalc | SecCalc | Trạng thái |
|------|--------|---------|---------|------|---------|---------|-----------|
| Z_ho | direct | reg=1 (Z TL) | — | — | — | — | ✅ |
| V_ho | interpolation | reg=1 (Z TL) | — | ZV-ver1 | — | — | ✅ |
| Z_haluu | direct | reg=4 (Z HL) | — | — | — | — | ✅ |
| Q_H1 | interpolation | reg=5 (P_H1) | — | HPQ-ver1 | — | — | ✅ |
| Q_H2 | interpolation | reg=6 (P_H2) | — | HPQ-ver1 | — | — | ✅ |
| Q_phat | formula | — | — | — | Q_H1 | Q_H2 | ✅ |
| Q_tran_td | interpolation | reg=1 (Z TL) | — | FFZQ-ver1 | — | — | ✅ |
| A_XTT_xa | direct | reg=2 (A van) | — | — | — | — | ✅ |
| Q_XTT_xa | interpolation | reg=2 (A) | reg=1 (Z) | ZAQ-ver3 | — | — | ✅ |
| Q_xa | formula | — | — | — | Q_tran_td | Q_XTT_xa | ✅ |
| Q_haluu | formula | — | — | — | Q_phat | Q_xa | ✅ |
| Q_vao_ho | balance | — | — | — | — | — | ✅ |
| Q_vao_tbt | moving_avg | — | — | — | Q_vao_ho | — | ✅ |
| Mua_1 | direct | reg=3 (Mưa 1) | — | — | — | — | ✅ |
| Mua_2 | direct | reg=7 (Mưa 2) | — | — | — | — | ✅ |
| A_XTT_tt | direct | reg=2 (A van) | — | — | — | — | ⚠️ Dùng chung sensor với A_XTT_xa (mô phỏng) |
| Q_XTT_tt | interpolation | reg=2 (A) | reg=1 (Z) | ZAQ-ver3 | — | — | ✅ |
| Q_vao_dubao | formula | — | — | — | — | — | ⏳ Meteoblue, bỏ qua |

---

## Tóm tắt calc_method

| calc_method | Mô tả | Cần field thêm |
|---|---|---|
| `direct` | Lấy `real_value` mới nhất từ sensor → result | — |
| `interpolation` | Tra bảng 1D (x→z) hoặc 2D bilinear (x,y→z) | `source_sensor`, [`secondary_sensor`], `interpolation_table` |
| `formula` | `v1 op v2` với v1/v2 là `CalculatedReading` mới nhất của 2 `CalculatedValue` khác | `source_calculated`, `secondary_calculated` ← **cần thêm vào model** |
| `balance` | Cân bằng nước: `(V(t)-V(t-1))/Δt + Q_phát + Q_XTT` | `delta_t_seconds` (config), ref đến V_ho/Q_H1/Q_H2/Q_XTT |
| `moving_avg` | Trung bình trượt N điểm gần nhất của 1 `CalculatedValue` | `source_calculated`, `moving_avg_points` (config) |

---

## Nhóm 1: Mực nước - Dung tích ✅

| Thông số | Code | Đơn vị | calc_method | source_sensor | secondary_sensor | interpolation_table |
|---|---|---|---|---|---|---|
| Mực nước thượng lưu | `Z_ho` | m | `direct` | Tự do (sensor đo TL) | — | — |
| Mực nước hạ lưu | `Z_haluu` | m | `direct` | Tự do (sensor đo HL) | — | — |
| Dung tích hồ chứa | `V_ho` | m³ | `interpolation` | Tự do (thường = sensor TL) | — | Bảng **ZV** |

### Ghi chú
- `direct`: lấy thẳng `real_value` mới nhất của sensor → ghi vào `CalculatedReading.result_value`
- `interpolation` ZV: x = Z (mực nước m) → z = V (dung tích m³), bảng 2 cột
- Tất cả sensor chọn tự do tại `/calculated-values/`

### Trạng thái
- Model/UI: ✅ đủ | Engine: ⏳ chưa build

---

## Nhóm 2: Lưu lượng

### 2.1 Lưu lượng qua nhà máy ✅

| Thông số | Code | Đơn vị | calc_method | source_sensor | interpolation_table |
|---|---|---|---|---|---|
| Q tổ máy 1 | `Q_H1` | m³/s | `interpolation` | Tự do (sensor P_H1) | Bảng **HPQ** |
| Q tổ máy 2 | `Q_H2` | m³/s | `interpolation` | Tự do (sensor P_H2) | Bảng **HPQ** |
| Q phát tổng | `Q_phat` | m³/s | `formula` | `source_calculated`=Q_H1 | `secondary_calculated`=Q_H2 |

### Ghi chú HPQ
- Bảng HPQ dạng `(H, P) → Q`, **H luôn = 0** hiện tại → engine dùng x = P, bỏ qua H
- Khi H ≠ 0 (tương lai) → nâng lên nội suy 2D + thêm `source_calculated` cho H

### 2.2 Lưu lượng xả ✅

| Thông số | Code | Đơn vị | calc_method | source_sensor | secondary_sensor | interpolation_table |
|---|---|---|---|---|---|---|
| Q xả tối thiểu | `Q_XTT` | m³/s | `interpolation` | Tự do (sensor Z_ho) | Tự do (sensor encoder độ mở A) | Bảng **ZAQ** |
| Q xả tràn tự do | `Q_tran_td` | m³/s | `interpolation` | Tự do (sensor Z_ho) | — | Bảng **FFZQ** |
| Q xả tổng | `Q_xa` | m³/s | `formula` | `source_calculated`=Q_XTT | `secondary_calculated`=Q_tran_td | — |

### Ghi chú FFZQ ✅ Đã xác nhận
- Bảng FFZQ là **1D thuần túy**: `Z_ho → Q_tran` (tràn tự do, không có van)
- Tên "FFZ" = Free Flow Z (mực nước tràn tự do)
- Cột A = FFZ (m) = mực nước hồ; Cột B = Q (m³/s) = tổng lưu lượng qua tràn
- Dải nội suy: 350–357.5m. Z < 350m (ngưỡng tràn) → Q = 0; Z > 357.5m → không nội suy được → hiển thị `-`
- Sensor đầu vào: **sensor Z_ho** (reg=1), không cần sensor thứ 2

### Ghi chú ZAQ ✅ Đã xác nhận
- Bảng ZAQ dạng `(A, Z) → Q`, nội suy **bilinear 2D**
- sensor1 = A (độ mở van, trục X); sensor2 = Z_ho (mực nước TL, trục Y)
- Ngoài dải nội suy → trả về `None`, không ghi `CalculatedReading`
- Đang dùng ver3 (MNC-973.25); ver2 (MNC-MNDBT) dự phòng theo thời kỳ hiệu lực

### 2.3 Lưu lượng vào hồ ✅

| Thông số | Code | Đơn vị | calc_method | Ghi chú |
|---|---|---|---|---|
| Q vào tức thời | `Q_vao_ho` | m³/s | `balance` | `(V(t)-V(t-1))/Δt + Q_H1 + Q_H2 + Q_XTT` |
| Q vào trung bình trượt | `Q_vao_tbt` | m³/s | `moving_avg` | Trung bình N điểm Q_vao_ho gần nhất |
| Q vào dự báo | `Q_vao_dubao` | m³/s | — | ⏭️ Bỏ qua (Meteoblue, làm sau) |

### Ghi chú balance ✅ Đã xác nhận
- **Δt = 900 giây (15 phút)** — cấu hình được tại `/project-settings/`
- Công thức: `Q_vao = (V(t) - V(t-1)) / Δt + Q_H1 + Q_H2 + Q_XTT_xa`
- **Q âm** sau tính toán → thay bằng giá trị dương gần nhất (theo SEHO), cấu hình được
- `V(t-1)` = CalculatedReading gần nhất của V_ho trước thời điểm hiện tại

### Ghi chú A_XTT_tt ⚠️ Cần xem xét thực tế
- Trong SEHO: `A_XTT_tt` là **độ mở van XTT tối thiểu theo quy trình vận hành**, không phải giá trị đo
- Trạm mô phỏng: tạm dùng chung sensor reg=2 với `A_XTT_xa` (chấp nhận được cho test)
- Thực tế triển khai: cần thêm sensor riêng hoặc đổi thành nhập thủ công / bảng Z→A_min

### Ghi chú moving_avg ✅ Đã xác nhận
- **N = số điểm trượt** — cấu hình được tại `/project-settings/`, mặc định = 1
- `Q_vao_tbt` lấy N `CalculatedReading` gần nhất của `Q_vao_ho` → tính mean

### 2.4 Lưu lượng hạ du ✅

| Thông số | Code | Đơn vị | calc_method | source_calculated | secondary_calculated |
|---|---|---|---|---|---|
| Q hạ du | `Q_haluu` | m³/s | `formula` | `Q_phat` | `Q_xa` |

---

## Nhóm 3: Mưa lưu vực ✅

| Thông số | Code | Đơn vị | calc_method | Ghi chú |
|---|---|---|---|---|
| Mưa tích lũy 24h mỗi trạm | `Mua_1`, `Mua_2`... | mm | `direct` | Lấy `real_value` từ sensor mưa của từng trạm |

### Ghi chú
- Hiển thị **theo từng trạm mưa** riêng trên `/monitor/` (không tổng hợp lại)
- Sensor mưa gửi giá trị tích lũy 24h hoặc tích lũy theo chu kỳ 15 phút
- Chu kỳ đo: **15 phút**
- Q vào dự báo từ Meteoblue: ⏭️ bỏ qua làm sau

---

## Nhóm 4: Mực nước hạ lưu (bổ sung) ✅

| Thông số | Code | Đơn vị | calc_method | Ghi chú |
|---|---|---|---|---|
| Z hạ lưu (tính từ QZ) | `Z_haluu` | m | `interpolation` | Bảng **QZ**: x = Q_xa → z = Z_haluu. Dùng thay cho `direct` nếu không có sensor HL |

### Ghi chú
- Nếu có sensor đo mực nước hạ lưu trực tiếp → dùng `direct`
- Nếu không có sensor → dùng `interpolation` bảng QZ (x = Q_xả_tổng)

---

## Thay đổi model cần thực hiện

| # | Thay đổi | Lý do |
|---|---|---|
| 1 | Thêm `source_calculated` (FK→CalculatedValue, null) | `formula`, `moving_avg` dùng CalculatedValue làm input |
| 2 | Thêm `secondary_calculated` (FK→CalculatedValue, null) | `formula` cần 2 CalculatedValue |
| 3 | Thêm `delta_t_seconds` (IntegerField, default=900) | `balance` cần Δt cấu hình được |
| 4 | Thêm `moving_avg_points` (IntegerField, default=1) | `moving_avg` cần N cấu hình được |
| 5 | Thêm `calc_method` choices: `balance`, `moving_avg` | 2 method mới |
| 6 | Bảng nội suy: loại bỏ các type thừa, giữ HPQ/ZAQ/ZV/QZ/FFZQ | Đúng với tài liệu SEHO |
