# Phân tích đầy đủ logic biểu đồ vận hành — dashboard.html

## 1. Cấu trúc vật lý

```
┌──────────────────────────────────────────────────────────────────┐
│ #ops-rain-chart   (height=140px)  chart.id='rain-chart'         │
│  Bar  (trục trái, màu #0ea5e9) : Lượng mưa chu kỳ              │
│  Line (trục phải, màu #38bdf8) : Tổng lượng mưa tích lũy       │
├──────────────────────────────────────────────────────────────────┤
│ #ops-main-chart   (height=360px)  chart.id='main-chart'         │
│  Q vào / Q vào tbt / Q ra / Q đập / Q phát / Z hồ / Q dự báo  │
└──────────────────────────────────────────────────────────────────┘
         ↑ group: 'ops-sync' → đồng bộ zoom/pan/crosshair
```

**7 series cố định** ở cả 2 chart (để yaxis padding bên trái/phải khớp nhau).  
Rain chart: `[Lượng mưa, _pad1, _pad2, _pad3, _pad4, Tổng lượng mưa, _pad5]`  
Main chart: `[Q vào, Q vào tbt, Q ra, Q đập, Q phát, Mực nước hồ, Q vào dự báo]`

---

## 2. Biến trạng thái toàn cục

| Biến | Giá trị mặc định | Ý nghĩa |
|---|---|---|
| `chart` | `null` | Instance ApexCharts main-chart |
| `rainChart` | `null` | Instance ApexCharts rain-chart |
| `currentObsHours` | `6` | Số giờ quá khứ đang xem |
| `currentForecastHours` | `6` | Số giờ tương lai đang xem |
| `currentDateMode` | `null` | `null`=live, `{from:Date, to:Date}`=range |
| `_fpDates` | `[]` | Flatpickr selected dates (nội bộ) |

---

## 3. Phân vùng thời gian (quá khứ – hiện tại – tương lai)

```
◄─── obsHours ────┤ NOW ├── forecastHours ──►

Sensor thực đo (OBS_CODES → api-chart-series):
  Mua_cv       ████████████│     │  ← bar dừng tại Now
  Mua_tong     ────────────│     │  ← line dừng tại Now
  Z_ho, Q_vao  ────────────│     │

Meteoblue dự báo (FORECAST_CODES → api-chart-series):
  Q_vao_dubao  ────────────│─────│──────────────────
               (có cả 2 phía, đường vắt qua Now)

Meteoblue lưới mưa (chưa tích hợp, chế độ "grid"):
  precip_avg               │░░░░░│░░░░░░░░░░░░░░░░░
               (chỉ từ Now trở đi, theo giờ)
```

**Vạch đỏ "Now"**: annotation `addXaxisAnnotation` chỉ thêm vào **main-chart**,
chỉ hiện khi `nowMs` được truyền (= chế độ live, không có trong range mode).

**Tính tiếp nối:**
- `Q_vao_dubao` nằm trong cùng request (OBS + FORECAST codes) → API trả dữ liệu từ `obsFrom` đến `fcastEnd`, bao gồm cả trước và sau Now → đường liền mạch tự nhiên
- `Mua_cv` / `Mua_tong` chỉ có data đến Now → thanh/đường dừng ở Now
- Mưa lưới (Meteoblue): chỉ có tương lai → bắt đầu từ Now
- Ghép 2 nguồn = **tiếp nối trực quan** quá khứ (sensor) ↔ tương lai (Meteoblue)

---

## 4. Inventory đầy đủ các hàm JS

### 4.1 Tiện ích (utility)

**`toUTCParam(date)`**
- Input: `Date` object
- Output: chuỗi `'YYYY-MM-DDTHH:MM'` (UTC, không timezone suffix)
- Dùng: truyền vào query param `?from=...&to=...`

**`vnDateToUTC(dateStr, hh, mm)`**
- Input: `'2026-04-20'`, giờ, phút theo giờ VN
- Output: `Date` UTC (trừ 7h)
- Dùng: chuyển ngày người dùng chọn (VN) → UTC

**`pts(arr)`**
- Input: `[{t: ms, v: number}, ...]`
- Output: `[[t, v], ...]`
- Dùng: chuẩn hóa dữ liệu từ API

**`mergeAdd(arrList)`**
- Input: mảng các series `[{t,v}]`
- Output: `[[t, sum_v], ...]` — cộng các series cùng timestamp
- Dùng: tính `Q_ra = Q_H1 + Q_H2 + Q_tran_td + Q_XTT_xa` và `Q_phát = Q_H1 + Q_H2`

**`insertGaps(data, thresholdMs)`**
- Input: `[[t, v], ...]`, ngưỡng ms
- Output: chèn `[t-1, null]` trước mỗi điểm có khoảng cách > threshold
- Mục đích: ApexCharts tự **đứt đường** tại vùng không có data thay vì nối ngang
- `thresholdMs = bucketMin * 3 * 60000` (3× bucket interval)

**`alignAll(seriesList)`**
- Input: mảng 7 series objects `{name, type, data: [[t,v]]}`
- Output: tất cả cùng bộ timestamps; series thiếu điểm nào → `null`
- Mục đích: shared tooltip hiển thị đầy đủ 7 series
- **Gọi ở**: `buildMainSeries` (main chart only — rain chart chưa dùng)

**`getXRange(allSeries)`**
- Input: mảng tất cả series (main + rain gộp lại)
- Output: `{min: ms, max: ms}` — timestamp min/max chung
- Dùng: đặt `xaxis.min/max` đồng nhất cho cả 2 chart

### 4.2 Build series

**`buildMainSeries(raw, bucketMin)`** → 7 series cho main-chart
```
[0] Q vào         = raw['Q_vao_ho']
[1] Q vào tbt     = raw['Q_vao_tbt']
[2] Q ra          = mergeAdd([Q_H1, Q_H2, Q_tran_td, Q_XTT_xa])
[3] Q đập         = raw['Q_tran_td']
[4] Q phát        = mergeAdd([Q_H1, Q_H2])
[5] Mực nước hồ  = raw['Z_ho']
[6] Q vào dự báo  = raw['Q_vao_dubao']
```
Mỗi series qua `insertGaps` rồi gọi `alignAll` trên cả 7.

**`buildRainSeries(raw, bucketMin)`** → 7 series cho rain-chart
```
[0] Lượng mưa      = raw['Mua_cv']    type='column'
[1] _pad1           = []
[2] _pad2           = []
[3] _pad3           = []
[4] _pad4           = []
[5] Tổng lượng mưa = raw['Mua_tong']  type='line'
[6] _pad5           = []
```
**Chưa** gọi `alignAll`.

### 4.3 Chart options

**`makeRainOptions(series, xRange)`**
- height: 140px
- toolbar: show=true nhưng ẩn download (chỉ zoom/pan/reset)
- xaxis: labels ẩn (không có nhãn thời gian dưới rain chart)
- 7 yaxis: trái=Lượng mưa (min:0), phải=Tổng lượng mưa (min:0), 5 cái ẩn
- Colors: `['#0ea5e9','#000','#000','#000','#000','#38bdf8','#000']`
- stroke.width: `[0,0,0,0,0,2,0]` (bar không stroke, line=2)
- legend: false

**`makeOptions(series, xRange)`**
- height: 360px
- xaxis: labels hiện (datetimeFormatter), xoay -45°
- 7 yaxis: trái=Q (shared cho 6 Q-series), phải=Z_ho (opposite), padding trùng YAXIS_LABEL_W=55px
- Colors: `['#22c55e','#ef4444','#64748b','#eab308','#8b5cf6','#3b82f6','#f97316']`
- Annotations: được đặt bên ngoài qua `opts.annotations` khi khởi tạo lần đầu
- legend: bottom, fontSize 11px

### 4.4 Loading & rendering

**`loadLive(obsHours, forecastHours)`**
```
now = new Date()
obsFrom  = now - obsHours×3600s
fcastEnd = forecastHours > 0 ? now + forecastHours×3600s : now
→ fetchAndRender(obsFrom, fcastEnd, now.getTime())
```

**`loadRange(fromDate, toDate)`**
```
→ fetchAndRender(fromDate, toDate, null)   // nowMs=null → không vạch Now
```

**`fetchAndRender(fromParam, toParam, nowMs)`**
```
1. setLoading(true) → spinner icon
2. fetch(API_URL + '?codes=' + ALL_CODES + '&from=...&to=...')
   ALL_CODES = OBS_CODES + ',' + FORECAST_CODES
   OBS_CODES = 'Q_vao_ho,Q_vao_tbt,Z_ho,Q_H1,Q_H2,Q_tran_td,Q_XTT_xa,Mua_cv,Mua_tong'
   FORECAST_CODES = 'Q_vao_dubao'
3. json.series → raw (dict code→[{t,v}])
   json.bucket_minutes → bucketMin
4. buildMainSeries(raw, bucketMin) → series[7]
5. buildRainSeries(raw, bucketMin)  → rainSeries[7]
6. xRange = getXRange(series + rainSeries)
7a. Nếu chart tồn tại:
    - updateOptions({xaxis:{min,max}}, rerender=false, animate=false)
    - updateSeries(series)
    - clearAnnotations() + addXaxisAnnotation(Now)
7b. Nếu chart=null:
    - opts = makeOptions(series, xRange)
    - if nowMs: opts.annotations = {xaxis:[{x:nowMs,...}]}
    - chart = new ApexCharts('#ops-main-chart', opts)
    - chart.render()
8. Tương tự cho rainChart (không có annotation Now)
9. setLoading(false)
```

**`reload()`**
```
if currentDateMode → loadRange(from, to)
else              → loadLive(currentObsHours, currentForecastHours)
```

**`setLoading(on)`** — toggle class `fa-spin` trên icon `#chart-refresh-icon`

### 4.5 Controls & event listeners

| Control | ID | Sự kiện | Hành động |
|---|---|---|---|
| Dropdown mưa | *(không có id)* | *(không có listener)* | **DEAD — chưa làm** |
| Số giờ quá khứ | `#chart-obs-hours` | `change` | `currentObsHours = value` → clear dateMode → `reload()` |
| Số giờ dự báo | `#chart-forecast-hours` | `change` | `currentForecastHours = value` → clear dateMode → `reload()` |
| Flatpickr range | `#chart-range-input` | `onChange` (2 dates) | set `currentDateMode` → `reload()` |
| Clear date | `#chart-range-clear` | `click` | fp.clear() → reset to 6h → `reload()` |
| Refresh | `#chart-refresh-btn` | `click` | clear all → 6h/6h → `reload()` |

**Auto-refresh**: `setInterval(5 phút)` chỉ chạy khi `!currentDateMode`

---

## 5. Vấn đề hiện tại (gaps)

| # | Vấn đề | Vị trí |
|---|---|---|
| 1 | Rain dropdown không có id, không có listener → **không làm gì** | template HTML |
| 2 | Option "Mưa lớn nhất" — sai, cần đổi thành "Trung bình lưới mưa" | template HTML |
| 3 | Obs options: `3h/6h/12h/24h/3ngày/7ngày` — thiếu `1h`, thừa `6h` | template HTML |
| 4 | Forecast options: chỉ đến `48h tới` — thiếu `3ngày/7ngày/10ngày` | template HTML |
| 5 | `buildRainSeries` không gọi `alignAll` — tooltip rain có thể lệch | JS |
| 6 | Rain-chart không có annotation "Now" | JS `fetchAndRender` |
| 7 | Chưa có `WATERSHED_ZONE_ID` trong context → không thể fetch Meteoblue | view + template |
| 8 | `buildRainSeriesGrid()` (Meteoblue rain) chưa tồn tại | JS |
| 9 | Refresh button reset cứng về `6h obs / 6h forecast` | JS |

---

## 6. Kế hoạch Hướng 1 — dropdown chuyển đổi nguồn mưa

### Chế độ `sensor` (mặc định) — "Mưa trung bình thực đo"
- **Bar** `[0]`: `Mua_cv` — trung bình 15 phút N trạm thực đo
- **Line** `[5]`: `Mua_tong` — tổng tích lũy từ sensor
- Nguồn: `api-chart-series` (đã có trong `OBS_CODES`)
- Phạm vi: quá khứ đến Now

### Chế độ `grid` — "Trung bình lưới mưa (Meteoblue)"
- **Bar** `[0]`: `precipitation_avg` từ Meteoblue — mm/h theo giờ
- **Line** `[5]`: cumsum tính tại browser (cộng dồn từng giờ)
- Nguồn: `GET /api/watershed/<zone_id>/weather/`
- Phạm vi: tương lai từ Now (~4 ngày, theo giờ)
- Lưu ý: granularity 1h, thô hơn sensor 15 phút
- Lưu ý: timestamps Meteoblue là giờ VN → cần `× 1 → UTC ms` cho ApexCharts

### Khi switch chế độ
- **Không** rebuild main-chart
- Chỉ gọi `rainChart.updateSeries(newRainSeries)` — 7 series giữ nguyên cấu trúc
- Nếu switch về sensor: `rainChart.updateSeries(buildRainSeries(lastRaw))` (dùng cache)
- Nếu switch về grid: fetch Meteoblue → `buildRainSeriesGrid(data)` → updateSeries

---

## 7. Options cần cập nhật

### `#chart-obs-hours`
```html
<option value="1">1 giờ</option>
<option value="3">3 giờ</option>
<option value="12">12 giờ</option>
<option value="24" selected>1 ngày</option>
<option value="72">3 ngày</option>
<option value="168">7 ngày</option>
```

### `#chart-forecast-hours`
```html
<option value="6">6 giờ</option>
<option value="12">12 giờ</option>
<option value="24">1 ngày</option>
<option value="72">3 ngày</option>
<option value="168">7 ngày</option>
<option value="240" selected>10 ngày</option>
```

---

## 8. Lưu ý kỹ thuật quan trọng

- **7 series cố định** — không thể thay đổi số lượng series sau khi chart render (phải destroy+recreate hoặc dùng updateSeries với đúng 7 phần tử)
- **yaxis alignment** — YAXIS_LABEL_W=55px đảm bảo 2 chart thẳng hàng; phải giữ nguyên khi rebuild
- **Meteoblue API** trả `precipitation_avg` là list float 24 phần tử (1h/giá trị)
- **Cache lastRaw** — cần lưu `raw` từ lần fetch cuối để rebuild rain chart khi switch về sensor mà không fetch lại
- **Range mode** không cần Meteoblue (quá khứ thuần) — chế độ grid chỉ có ý nghĩa trong live mode
