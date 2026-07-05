# Phân tích cấu trúc template: (NSMO) - Báo cáo phát điện

File: `nsmo_phatdien.xlsx`  
Chu kỳ dữ liệu mẫu: 5 phút (tính từ 00:00 đến ~14:35 ngày 2026-04-20)  
Số sheet: **3** → `Operation data`, `H1`, `H2`

> **CV codes có trong DB** (từ `CalculatedValue`):  
> `Z_ho`, `Z_ho_dubao`, `Z_haluu`, `Z_haluu_dubao`  
> `Q_vao_ho`, `Q_vao_tbt`, `Q_vao_dubao`  
> `Q_haluu`, `Q_haluu_dubao`  
> `Q_H1`, `Q_H2`, `Q_phat`  
> `Q_XTT_tt`, `Q_XTT_xa`, `Q_tran_td`, `Q_xa`  
> `V_ho`, `V_haluu`  
> `A_XTT_tt`, `A_XTT_xa`  
> `Mua_1`, `Mua_2`

---

## Sheet 1: `Operation data`

Dữ liệu tổng hợp vận hành toàn trạm, chu kỳ 5 phút.

- **Kích thước mẫu**: 178 hàng × 27 cột (2 hàng header + data từ hàng 3)
- **Header 2 cấp** (có merged cells — xem chi tiết bên dưới)

### Bố cục merged header

```
Row 1 (nhóm):   A1:A2       B1:B2     C1:H1                        I1:N1                       O1:R1    S1:T1     U1:U2      V1:V2  W1:W2   X1:Y1      Z1:AA1
                Thời gian  Lượng mưa  Lưu lượng vào và dự báo 1h  Mực nước - Dung tích        Tổ máy  Cửa van  Tràn TD    QTT    ∑Q phát ∑Q xả đập  ∑Q ra

Row 2 (detail):            (merged)   C          D            E          F          G         H
                                     Qv-HC    Qv tbt-HC   Qv DB-HC  Qv-Hạ lưu  Qv tbt-HL  Qv DB-HL
                                          I          J          K         L          M          N
                                       Z-HC      Z DB-HC     V-HC      Z-HL       Z DB-HL    V-HL
                                          O      P           Q         R
                                          H1    Q-H1         H2       Q-H2
                                          S       T
                                         XTT   Q-XTT
                                                             X         Y          Z          AA
                                                           HC (xa)  HL (xa)   HC (ra)   HL (ra)
```

### Mapping cột → CV code

| Cột | Tên đầy đủ | CV code | Có dữ liệu? |
|-----|-----------|---------|-------------|
| A | Thời gian | timestamp UTC+7 | ✅ |
| B | Lượng mưa (mm) | `Mua_1` hoặc `Mua_2` | ✅ (chọn 1 trạm) |
| C | Qv-Hồ chứa (m³/s) | `Q_vao_ho` | ✅ |
| D | Qv tbt-Hồ chứa (m³/s) | `Q_vao_tbt` | ✅ |
| E | Qv DB-Hồ chứa (m³/s) | `Q_vao_dubao` | ✅ |
| F | Qv-Hạ lưu (m³/s) | `Q_haluu` | ✅ |
| G | Qv tbt-Hạ lưu (m³/s) | `Q_haluu` (trung bình tbt) | ⚠️ null (chưa có CV tbt hạ lưu) |
| H | Qv DB-Hạ lưu (m³/s) | `Q_haluu_dubao` | ✅ |
| I | Z-Hồ chứa (m) | `Z_ho` | ✅ |
| J | Z DB-Hồ chứa (m) | `Z_ho_dubao` | ✅ |
| K | V-Hồ chứa (m³) | `V_ho` | ✅ |
| L | Z-Hạ lưu (m) | `Z_haluu` | ✅ |
| M | Z DB-Hạ lưu (m) | `Z_haluu_dubao` | ✅ |
| N | V-Hạ lưu (m³) | `V_haluu` | ✅ |
| O | H1 — cột nước tổ máy 1 (m) | — | ❌ null (không có sensor) |
| P | Q-H1 (m³/s) | `Q_H1` | ✅ |
| Q | H2 — cột nước tổ máy 2 (m) | — | ❌ null (không có sensor) |
| R | Q-H2 (m³/s) | `Q_H2` | ✅ |
| S | XTT — độ mở cửa van (m) | `A_XTT_tt` hoặc `A_XTT_xa` | ✅ |
| T | Q-XTT (m³/s) | `Q_XTT_tt` hoặc `Q_XTT_xa` | ✅ |
| U | Tràn tự do (m³/s) | `Q_tran_td` | ✅ |
| V | QTT-XTT (tổng qua cửa tràn) | `Q_XTT_tt + Q_XTT_xa + Q_tran_td` | ✅ tính |
| W | ∑Q phát = Q-H1 + Q-H2 | `Q_phat` hoặc `Q_H1 + Q_H2` | ✅ |
| X | ∑Q xả đập-Hồ chứa | `Q_xa` hoặc tính | ✅ |
| Y | ∑Q xả đập-Hạ lưu | — | ❌ null |
| Z | ∑Q ra-Hồ chứa | = X | ✅ (= X) |
| AA | ∑Q ra-Hạ lưu | — | ❌ null |

---

## Sheet 2: `H1` (Tổ máy 1) — Sheet 3: `H2` (Tổ máy 2)

Cấu trúc **giống hệt nhau**, 1 hàng header, data từ hàng 2, chu kỳ 5 phút.

- **Kích thước mẫu**: 176 hàng × 10 cột
- **Không có merged cells**

### Bố cục cột

| Cột | Tên | CV code (H1 / H2) | Có dữ liệu? |
|-----|-----|-------------------|-------------|
| A | Bắt đầu (HH:MM) | tính từ timestamp | ✅ |
| B | Kết thúc (HH:MM) | Bắt đầu + interval | ✅ tính |
| C | Chu kỳ (số thứ tự, đếm từ 1) | tính | ✅ tính |
| D | T.Thái Xả (1=đang xả, 0=dừng) | — | ❌ null (không có sensor digital) |
| E | Qxả (m³/s) | `Q_H1` / `Q_H2` | ✅ |
| F | Qvề (m³/s) | `Q_vao_ho` | ✅ |
| G | Qmáy (m³/s) | `Q_H1` / `Q_H2` | ✅ (= E) |
| H | CS Thực phát (MW) | — | ❌ null (không có sensor công suất) |
| I | CS Khả phát (MW) | — | ❌ null (thông số thiết kế) |
| J | Mực nước cuối ngày (m) | `Z_ho` tại điểm cuối interval | ✅ (last value) |

---

## Tổng kết

### ✅ Tính được (20/27 cột Operation data, 7/10 cột H1/H2)

| CV code | Dùng cho cột |
|---------|-------------|
| `Z_ho` | I (Operation), J (H1/H2) |
| `Z_ho_dubao` | J (Operation) |
| `Z_haluu` | L (Operation) |
| `Z_haluu_dubao` | M (Operation) |
| `V_ho` | K (Operation) |
| `V_haluu` | N (Operation) |
| `Q_vao_ho` | C (Operation), F (H1/H2) |
| `Q_vao_tbt` | D (Operation) |
| `Q_vao_dubao` | E (Operation) |
| `Q_haluu` | F (Operation) |
| `Q_haluu_dubao` | H (Operation) |
| `Q_H1` | P (Operation), E+G (H1) |
| `Q_H2` | R (Operation), E+G (H2) |
| `Q_XTT_tt` / `Q_XTT_xa` | T (Operation) |
| `A_XTT_tt` / `A_XTT_xa` | S (Operation) |
| `Q_tran_td` | U (Operation) |
| `Q_phat` / `Q_H1+Q_H2` | W (Operation) |
| `Q_xa` / tính | X, Z (Operation) |
| `Mua_1` hoặc `Mua_2` | B (Operation) |

### ❌ Null (không có sensor)

| Cột | Lý do |
|-----|-------|
| O, Q (H1, H2 tổ máy — cột nước, m) | Không có sensor cột nước tổ máy |
| Y, AA (xả đập / ra — hạ lưu) | Không có CV phân tách |
| G (Qv tbt-Hạ lưu) | Chưa có CV tbt cho hạ lưu |
| D (T.Thái Xả trong H1/H2) | Không có sensor digital trạng thái |
| H (CS Thực phát MW) | Không có sensor công suất điện |
| I (CS Khả phát MW) | Thông số thiết kế, không đo được |

---

## Kế hoạch API

### Endpoint
```
GET /api/reports/data/?type=nsmo_phatdien&date=2026-04-20&interval=5m
```

**Params:**
| Param | Giá trị | Mô tả |
|-------|---------|-------|
| `type` | `nsmo_phatdien` | Loại báo cáo |
| `date` | `YYYY-MM-DD` | Chỉ 1 ngày duy nhất |
| `interval` | `5m` `15m` `30m` `1h` `3h` `1d` | Chu kỳ gộp |

### Interval → số phút
```
5m  → 5    | 15m → 15   | 30m → 30
1h  → 60   | 3h  → 180  | 1d  → 1440
```

### Response JSON
```json
{
  "operation": [
    {
      "ThoiGian":     "00:00",       // HH:MM UTC+7
      "LuongMua":     0.482,         // Mua_1
      "Qv_HC":        0.773,         // Q_vao_ho
      "Qv_tbt_HC":    0.773,         // Q_vao_tbt
      "Qv_DB_HC":     0.744,         // Q_vao_dubao
      "Qv_HL":        null,          // Q_haluu (nếu có)
      "Qv_tbt_HL":    null,          // ❌ chưa có CV
      "Qv_DB_HL":     null,          // Q_haluu_dubao
      "Z_HC":         961.794,       // Z_ho
      "Z_DB_HC":      961.795,       // Z_ho_dubao
      "V_HC":         1634662,       // V_ho
      "Z_HL":         null,          // Z_haluu
      "Z_DB_HL":      null,          // Z_haluu_dubao
      "V_HL":         null,          // V_haluu
      "H1":           null,          // ❌ null
      "Q_H1":         0.0,           // Q_H1
      "H2":           null,          // ❌ null
      "Q_H2":         0.0,           // Q_H2
      "A_XTT":        0.128,         // A_XTT_tt
      "Q_XTT":        0.501,         // Q_XTT_tt
      "Q_tran_td":    0.0,           // Q_tran_td
      "QTT":          0.501,         // Q_XTT_tt + Q_XTT_xa + Q_tran_td
      "Q_phat":       0.0,           // Q_H1 + Q_H2
      "Q_xa_HC":      0.501,         // Q_xa
      "Q_xa_HL":      null,          // ❌ null
      "Q_ra_HC":      0.501,         // = Q_xa_HC
      "Q_ra_HL":      null           // ❌ null
    }
  ],
  "h1": [
    {
      "BatDau":       "00:00",
      "KetThuc":      "00:05",
      "ChuKy":        1,
      "TThai_xa":     null,          // ❌ null
      "Qxa":          0.501,         // Q_H1
      "Qve":          1.867,         // Q_vao_ho
      "Qmay":         0.501,         // Q_H1
      "CS_thuc":      null,          // ❌ null
      "CS_kha":       null,          // ❌ null
      "MN_cuoi":      961.802        // Z_ho tại điểm cuối interval
    }
  ],
  "h2": [ /* cấu trúc giống h1, dùng Q_H2 cho Qxa và Qmay */ ]
}
```

### Logic gộp theo interval

```python
# Với interval=5m: lấy từng bản ghi CalculatedReading
# Với interval=1h: GROUP BY FLOOR(minute/60) → avg() mỗi nhóm
# Với interval=1d: 1 hàng duy nhất — avg() cả ngày

# MN_cuoi (cột J trong H1/H2):
#   - interval != 1d: Z_ho tại timestamp cuối của interval (last, không phải avg)
#   - interval == 1d: Z_ho tại 23:59 hoặc bản ghi cuối cùng trong ngày
```
