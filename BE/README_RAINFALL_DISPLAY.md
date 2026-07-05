# Giải thích hiển thị lượng mưa — trang `/monitor/`

## Card "MƯA LƯU VỰC 24H"

### Số lớn (mm) — trung bình lưu vực

```
Số lớn = trung bình(Mua_1, Mua_2, ..., Mua_N)
       chỉ tính các trạm ĐANG ONLINE (có ít nhất 1 reading trong DB)
```

- Mỗi `Mua_n` = giá trị **tích lũy từ 0h hôm nay** (sensor counter reset lúc 0h)
- Trạm offline (chưa bao giờ gửi dữ liệu) bị **bỏ qua** — không kéo thấp trung bình
- Danh sách trạm **tự động** theo DB, không hardcode

**Ví dụ:**
| Trạm | Giá trị | Online? | Tính vào avg? |
|---|---|---|---|
| Bai Vang | 0 mm | ✅ | ✅ |
| Nam Xay | 618 mm | ✅ | ✅ |
| Trạm mới | — | ❌ (offline) | ❌ |

→ Số lớn = (0 + 618) / 2 = **309 mm**

---

### Danh sách từng trạm

Mỗi dòng hiển thị:
- **Tên trạm** — lấy từ `CalculatedValue.name`
- **Giá trị** (mm) — `CalculatedReading` mới nhất của `Mua_n` = tích lũy từ 0h
- **Giờ cập nhật** — thời điểm reading mới nhất

---

## Nguồn dữ liệu

| CV code | Loại | Nguồn | Ý nghĩa |
|---|---|---|---|
| `Mua_1`, `Mua_2`, ... | `direct` | Sensor DI qua MQTT | Tích lũy từ 0h tại từng trạm |
| `Mua_cv` | `rainfall_avg` | Tính từ engine mỗi 15 phút | Trung bình Δ15 phút của N trạm (dùng cho biểu đồ bar) |
| `Mua_tong` | `sum` | Tính từ engine mỗi 15 phút | Tổng tích lũy gộp tất cả trạm (dùng cho biểu đồ line) |

---

## Cách thêm/xóa trạm mưa

Vào trang **Cài đặt → Giá trị tính toán**, nhóm "MƯA LƯU VỰC 24H":
- **Thêm trạm**: tạo `Mua_n` mới + tự động cập nhật `Mua_cv.formula` và `Mua_tong.formula`
- **Xóa trạm**: xóa `Mua_n` + tự động cập nhật lại formula

Card `/monitor/` sẽ **tự động hiển thị** trạm mới mà không cần sửa code.

---

## Lưu ý sensor

Nếu giá trị tích lũy bất thường (VD: 618 mm/ngày):
1. Kiểm tra **đơn vị**: sensor gửi mm hay 0.1mm/pulse?
2. Kiểm tra **reset**: sensor có reset counter về 0 lúc 0h không?
3. Kiểm tra **hệ số**: MQTT listener có nhân/chia hệ số quy đổi không?
