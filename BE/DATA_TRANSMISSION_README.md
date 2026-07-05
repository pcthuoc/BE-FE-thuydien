# Truyền Dữ Liệu — Đặc tả từng đơn vị nhận

> Tài liệu này mô tả cấu hình, giao thức và định dạng dữ liệu cho từng đơn vị nhận.
> Cập nhật dần khi xác nhận thông số thực tế.

---

## 1. Tổng cục Khí tượng Thủy văn (TCKTTV)

**`receiver_type`**: `TCKTTV`

### Thông tin kết nối
| Trường | Giá trị |
|--------|---------|
| Giao thức | *(FTP / HTTP / ?)* |
| Endpoint | *(chưa xác định)* |
| Username | *(chưa xác định)* |
| Password | *(chưa xác định)* |
| Port | *(chưa xác định)* |

### Tần suất & định dạng
| Trường | Giá trị |
|--------|---------|
| Tần suất | *(phút)* |
| Trễ (delay) | *(phút)* |
| Định dạng file/payload | *(chưa xác định)* |
| Mã tỉnh (province_code) | *(VD: LCA, 10, ...)* |

### Các loại yếu tố (symbol_type) áp dụng
| symbol_type | Mô tả | Trong model? |
|---|---|---|
| `LUULUONG` | Lưu lượng | ✅ |
| `LUULUONGVAO` | Lưu lượng vào hồ | ✅ |
| `LUULUONGVAODUBAO` | Lưu lượng vào dự báo | ✅ |
| `MUCNUOC` | Mực nước | ✅ |
| `MUCNUOCDUBAO` | Mực nước dự báo | ❌ **Cần thêm vào model** |
| `LUONGMUA` | Lượng mưa | ✅ |

### Yếu tố truyền
| Ký hiệu (symbol) | Loại (symbol_type) | Ký hiệu phụ (sub_symbol) | Kiểu dữ liệu (data_format) | Nguồn dữ liệu | Kinh độ | Vĩ độ |
|---|---|---|---|---|---|---|
| *(chờ bổ sung)* | | | | | | |

### Ghi chú
- `MUCNUOCDUBAO` chưa có trong `SYMBOL_TYPE_CHOICES` → cần thêm vào model + migration

---

## 2. Cục Quản lý Tài nguyên nước (CUC_TNN)

**`receiver_type`**: `CUC_TNN`

### Thông tin kết nối
| Trường | Giá trị |
|--------|---------|
| Giao thức | *(FTP / HTTP / ?)* |
| Endpoint | *(chưa xác định)* |
| Username | *(chưa xác định)* |
| Password | *(chưa xác định)* |
| Port | *(chưa xác định)* |

### Tần suất & định dạng
| Trường | Giá trị |
|--------|---------|
| Tần suất | *(phút)* |
| Trễ (delay) | *(phút)* |
| Định dạng file/payload | *(chưa xác định)* |
| Mã tỉnh (province_code) | *(VD: LCA, 10, ...)* |

### Các loại yếu tố (symbol_type) áp dụng
| symbol_type | Mô tả | Trong model? |
|---|---|---|
| `LUULUONG` | Lưu lượng | ✅ |
| `LUULUONGVAO` | Lưu lượng vào hồ | ✅ |
| `MUCNUOC` | Mực nước | ✅ |
| `DUNGTICH` | Dung tích hồ | ✅ |

> **Nhận xét**: Cục TNN không có dự báo (LUULUONGVAODUBAO, MUCNUOCDUBAO), không có lượng mưa.

### Yếu tố truyền
| Ký hiệu (symbol) | Loại (symbol_type) | Ký hiệu phụ (sub_symbol) | Kiểu dữ liệu (data_format) | Nguồn dữ liệu | Kinh độ | Vĩ độ |
|---|---|---|---|---|---|---|
| *(chờ bổ sung)* | | | | | | |

### Ghi chú
- *(bổ sung khi có thông tin)*

---

## 3. Bộ Công Thương (BO_CONG_THUONG)

**`receiver_type`**: `BO_CONG_THUONG`

### Thông tin kết nối
| Trường | Giá trị |
|--------|---------|
| Giao thức | *(FTP / HTTP / ?)* |
| Endpoint | *(chưa xác định)* |
| Username | *(chưa xác định)* |
| Password | *(chưa xác định)* |
| Port | *(chưa xác định)* |

### Tần suất & định dạng
| Trường | Giá trị |
|--------|---------|
| Tần suất | *(phút)* |
| Trễ (delay) | *(phút)* |
| Định dạng file/payload | *(chưa xác định)* |
| Mã tỉnh (province_code) | *(VD: LCA, 10, ...)* |

### Các loại yếu tố (symbol_type) áp dụng
| symbol_type | Mô tả | Trong model? |
|---|---|---|
| `LUULUONG` | Lưu lượng | ✅ |
| `LUULUONGVAO` | Lưu lượng vào hồ | ✅ |
| `LUULUONGVAODUBAO` | Lưu lượng vào dự báo | ✅ |
| `MUCNUOC` | Mực nước | ✅ |
| `MUCNUOCDUBAO` | Mực nước dự báo | ❌ **Cần thêm vào model** |
| `DUNGTICH` | Dung tích hồ | ✅ |
| `LUONGMUA` | Lượng mưa | ✅ |

> **Nhận xét**: Giống Tổng cục KTTV — đầy đủ nhất, cũng cần `MUCNUOCDUBAO`.

### Yếu tố truyền
| Ký hiệu (symbol) | Loại (symbol_type) | Ký hiệu phụ (sub_symbol) | Kiểu dữ liệu (data_format) | Nguồn dữ liệu | Kinh độ | Vĩ độ |
|---|---|---|---|---|---|---|
| *(chờ bổ sung)* | | | | | | |

### Ghi chú
- `MUCNUOCDUBAO` chưa có trong `SYMBOL_TYPE_CHOICES` → cần thêm vào model + migration

---

## Tổng hợp: Loại ký hiệu → Đối tượng → CalculatedValue

| symbol_type | Đối tượng | CalculatedValue code | Tình trạng |
|---|---|---|---|
| `LUULUONG` | H1 | `Q_H1` | ✅ |
| `LUULUONG` | H2 | `Q_H2` | ✅ |
| `LUULUONG` | Tràn tự do | `Q_tran_td` | ✅ |
| `LUULUONG` | XTT | `Q_XTT_xa` | ✅ |
| `LUULUONGVAO` | Hồ chứa | `Q_vao_ho` | ✅ |
| `LUULUONGVAO` | Hạ lưu | `Q_haluu` | ✅ có trong seed (`Q_haluu`) |
| `LUULUONGVAODUBAO` | Hồ chứa | `Q_vao_dubao` | ⚠️ seed rồi, chưa có engine tính |
| `LUULUONGVAODUBAO` | Hạ lưu | `Q_haluu_dubao` | ❌ chưa có — cần thêm |
| `MUCNUOC` | Hồ chứa | `Z_ho` | ✅ |
| `MUCNUOC` | Hạ lưu | `Z_haluu` | ✅ |
| `MUCNUOCDUBAO` | Hồ chứa | `Z_ho_dubao` | ❌ chưa có — cần thêm |
| `MUCNUOCDUBAO` | Hạ lưu | `Z_haluu_dubao` | ❌ chưa có — cần thêm |
| `DUNGTICH` | Hồ chứa | `V_ho` | ✅ |
| `DUNGTICH` | Hạ lưu | `V_haluu` | ❌ chưa có — cần thêm |
| `LUONGMUA` | Trạm mưa | StationSensor trực tiếp | ✅ |

### Tổng kết cần thêm CalculatedValue
| Code | Tên | Đơn vị | Ghi chú |
|---|---|---|---|
| `Q_haluu_dubao` | Q hạ lưu dự báo | m³/s | Cần xác nhận có tính không |
| `Z_ho_dubao` | Mực nước hồ chứa dự báo | m | Cần xác nhận có tính không |
| `Z_haluu_dubao` | Mực nước hạ lưu dự báo | m | Cần xác nhận có tính không |
| `V_haluu` | Dung tích hạ lưu | m³ | Cần xác nhận có tính không |

| symbol_type | TCKTTV | Cục TNN | Bộ CT | Trong model hiện tại |
|---|:---:|:---:|:---:|:---:|
| `LUULUONG` | ✅ | ✅ | ✅ | ✅ |
| `LUULUONGVAO` | ✅ | ✅ | ✅ | ✅ |
| `LUULUONGVAODUBAO` | ✅ | ❌ | ✅ | ✅ |
| `MUCNUOC` | ✅ | ✅ | ✅ | ✅ |
| `MUCNUOCDUBAO` | ✅ | ❌ | ✅ | ❌ **→ Cần thêm** |
| `DUNGTICH` | ❌ | ✅ | ✅ | ✅ |
| `LUONGMUA` | ✅ | ❌ | ✅ | ✅ |

**Việc cần làm**: Thêm `MUCNUOCDUBAO` vào `SYMBOL_TYPE_CHOICES` trong model.

---

## Phân tích trường "Đối tượng truyền"

**Mô tả**: Multi-select — danh sách đối tượng **phụ thuộc vào loại yếu tố** đã chọn. Chọn loại yếu tố nào thì chỉ hiện các đối tượng phù hợp với loại đó.

### Mapping: Loại yếu tố → Đối tượng truyền có thể chọn
| symbol_type | Đối tượng truyền |
|---|---|
| `MUCNUOC` | Hồ chứa, Hạ lưu |
| `MUCNUOCDUBAO` | Hồ chứa, Hạ lưu |
| `LUULUONG` | H1, H2, Tràn tự do, XTT |
| `LUULUONGVAO` | Hồ chứa, Hạ lưu |
| `LUULUONGVAODUBAO` | Hồ chứa, Hạ lưu |
| `DUNGTICH` | Hồ chứa, Hạ lưu |
| `LUONGMUA` | Trạm mưa (chọn từ StationSensor) |

### Các đối tượng truyền hiện biết
| Giá trị | Mô tả |
|---|---|
| `HO_CHUA` | Hồ chứa |
| `HA_LUU` | Hạ lưu |
| `H1` | Tổ máy H1 |
| `H2` | Tổ máy H2 |
| `TRAN_TU_DO` | Tràn tự do |
| `XTT` | Xả tràn thường (XTT) |
| `TRAM_MUA` | Trạm mưa — chọn từ StationSensor, không phải đối tượng cố định |

### Ví dụ
- Yếu tố `QDEN` + loại `LUULUONGVAO` → chọn được cả **Hồ chứa** + **Hạ lưu**
- Yếu tố dung tích + loại `DUNGTICH` → chỉ chọn **Hồ chứa**

### Tác động lên model
- `DataTransmissionFactor` chưa có trường này
- Cần thêm M2M hoặc JSONField lưu danh sách đối tượng đã chọn
- Logic frontend: khi chọn `symbol_type` → filter danh sách đối tượng tương ứng

> ⚠️ **Chưa implement** — cần xác nhận đủ mapping trước khi code

---

## Phân tích các trường còn lại của yếu tố truyền

### Trạng thái truyền (`status`)
| Giá trị | Mô tả |
|---|---|
| `live` | Truyền thực |
| `test` | Truyền thử |
| `error` | Lỗi thiết bị |

> ✅ Đã có trong model (`TRANSMISSION_STATUS_CHOICES`)

---

### Đơn vị (`unit`)
- Nhập tay tự do (VD: `m³/s`, `m`, `mm`, `10⁶m³`)
- ⚠️ **Chưa có trong model** — cần thêm `CharField`

---

### Kiểu dữ liệu (`data_type`)
| Giá trị | Mô tả | Trường bổ sung bắt buộc |
|---|---|---|
| `calculation` | Dữ liệu tính toán | Không |
| `observation` | Quan trắc | **Kinh độ, Vĩ độ, Ký hiệu phụ** |

> Khi chọn **Quan trắc** → form hiện thêm 3 trường: `longitude`, `latitude`, `sub_symbol`
>
> ✅ `longitude`, `latitude`, `sub_symbol` đã có trong model
>
> ⚠️ Giá trị `calculation` / `observation` chưa có trong `DATA_FORMAT_CHOICES` — hiện tại model chỉ có `obsdata` / `predata` → cần xem lại mapping

---

## Tổng hợp các nguồn dữ liệu hiện có

| Code | Mô tả | Đơn vị |
|------|-------|--------|
| `Q_vao_ho` | Lưu lượng vào hồ (tức thời) | m³/s |
| `Q_vao_tbt` | Lưu lượng vào hồ (TBT) | m³/s |
| `Q_vao_dubao` | Lưu lượng vào hồ (dự báo) | m³/s |
| `Z_ho` | Mực nước thượng lưu | m |
| `Z_haluu` | Mực nước hạ lưu | m |
| `V_ho` | Dung tích hồ | 10⁶ m³ |
| `Q_H1` | Lưu lượng qua tổ máy H1 | m³/s |
| `Q_H2` | Lưu lượng qua tổ máy H2 | m³/s |
| `Q_tran_td` | Lưu lượng xả tràn | m³/s |
| `Q_XTT_xa` | Lưu lượng xả cửa xả thực tế | m³/s |
| `A_XTT_xa` | Độ mở cửa XTT (xả) | m |
| `A_XTT_tt` | Độ mở cửa XTT (tính toán) | m |
| `Q_XTT_tt` | Lưu lượng XTT (tính toán) | m³/s |
| `Mua_1`, `Mua_2` | Lượng mưa trạm 1, 2 | mm |
