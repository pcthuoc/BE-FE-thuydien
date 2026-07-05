# Sensor Channels README

Tai lieu nay luu cac thong tin nghiep vu da thong nhat ban dau ve kenh cam bien cho moi tram.
Muc tieu: chot cau truc du lieu truoc, UI/HTML se xu ly sau.

## 1) Tong quan 1 tram

Moi tram co cac kenh/coi giao tiep co dinh sau:

1. 8 kenh Analog
2. 2 kenh Encoder
3. 1 kenh Digital Input
4. 2 kenh RS485 rieng biet
5. 1 kenh Modbus TCP qua cong LAN
6. 1 kenh RS485 Duplex theo chuan IEC62056

Ghi chu:
- RS485 Duplex (IEC62056) la nhanh rieng, khong gop chung voi RS485 thuong.
- RS485/Modbus TCP duoc xem la kenh truyen thong de doc thiet bi con.

## 2) Dinh huong mo hinh du lieu (ban dau)

Nen tach 2 lop:

1. Lop Channel Config (cau hinh kenh):
- Kenh nao dang bat/tat
- Loai kenh
- Mapping kenh vat ly (A1..A8, E1..E2, DI1, RS485-1, RS485-2, TCP-1, RS485-DUPLEX)

2. Lop Sensor Binding (gan cam bien vao kenh):
- Ten cam bien
- Don vi
- Cong thuc/quy doi
- Nguong canh bao
- Quy tac lay mau

### 2.1 Truong cau hinh chung cho sensor

Bo truong chung de ap dung cho nhieu loai sensor:

- unit = CharField(max_length=50, blank=True, default='')
- calc_mode = CharField(max_length=30, choices=CALC_MODE_CHOICES, default=CALC_MODE_WEIGHT)
- weight = DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
- x1 = DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
- y1 = DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
- x2 = DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
- y2 = DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)

Y nghia:
- Day la cau hinh quy doi (config), khong phai ban ghi du lieu do theo thoi gian.
- calc_mode quyet dinh cach tinh gia tri quy doi.

### 2.2 Raw value va real value

Da thong nhat khai niem:

- raw_value: gia tri tho doc truc tiep tu thiet bi/kenh.
- real_value: gia tri sau quy doi theo calc_mode va tham so cau hinh.

Khuyen nghi model:
- SensorConfig chua cac truong cau hinh (unit, calc_mode, weight, x1..y2).
- SensorReading chua gia tri runtime (raw_value, real_value, quality, timestamp).

Cong thuc quy doi tam thoi (se chot chi tiet theo tung loai sensor):
- mode = weight: real_value = raw_value * weight
- mode = interpolation_2point: noi suy tu (x1, y1), (x2, y2)

### 2.3 Truong thoi gian va loai du lieu gui len (da chot)

Ngoai gia tri do, ban ghi reading can luu ro nguon thoi gian va kieu du lieu:

1. measured_at (bat buoc):
- Thoi diem do duoc lay tu phan cung/thiet bi (device timestamp).

2. received_at (bat buoc):
- Thoi diem server nhan duoc ban tin.

3. ingest_type (bat buoc):
- realtime: du lieu gui truc tiep gan thoi diem do.
- backfill: du lieu gui bu do mat ket noi/tre truyen.

4. delay_seconds (khuyen nghi):
- delay_seconds = received_at - measured_at.
- Dung de danh gia chat luong truyen thong va phat hien gui bu.

Nguyen tac nghiep vu:
- measured_at la moc thoi gian chinh khi ve bieu do/phan tich.
- received_at dung cho audit, theo doi do tre, canh bao mat ket noi.
- ingest_type giup tach bao cao realtime va du lieu bu.
- Khong duoc ghi de measured_at bang thoi gian server neu payload da co thoi gian tu thiet bi.

Goi y quality/flags bo sung:
- is_late: true neu delay_seconds vuot nguong cho phep.
- source_clock_ok: danh dau dong ho thiet bi co dang tin cay hay khong.

## 3) Danh sach kenh logic can quan ly

- Analog: A1, A2, A3, A4, A5, A6, A7, A8
- Encoder: E1, E2
- Digital input: DI1
- RS485: RS485-1, RS485-2
- Modbus TCP: TCP-1
- RS485 Duplex IEC62056: IEC62056-1

## 3.1 Quy tac dat ten kenh (da chot)

Nguyen tac chung:
- channel_code la co dinh theo phan cung.
- display_name duoc phep dat lai theo nghiep vu van hanh.
- Neu display_name trong, fallback hien thi theo channel_code.

Ap dung:
- Analog A1..A8: cho phep dat ten tung kenh.
- Encoder E1..E2: cho phep dat ten tung kenh.
- Digital input DI1: cho phep dat ten + label trang thai ON/OFF theo nghiep vu.

## 3.2 RS485 Modbus (RS485-1, RS485-2) - dac ta day du

Quyet dinh moi (da chot):
- Khong dung 1 truong bus_name de phan biet RS485-1/RS485-2.
- Tach thanh 2 model rieng cho 2 bus:
	- RS485Bus1SensorConfig
	- RS485Bus2SensorConfig
- Moi bus co display_name rieng de dat ten theo nghiep vu (vi du: "Bus luu luong", "Bus moi truong").

Voi moi model RS485 kieu Modbus, bo truong toi thieu de cau hinh 1 diem do:

1. bus_display_name (ten hien thi cua bus)
2. slave_id: dia chi thiet bi tren bus
3. register_address: dia chi thanh ghi
4. function_code: 03 hoac 04 (co the mo rong 01/02/05/06/16)
5. register_type: holding/input/coil/discrete (neu can tach ro)
6. data_type: int16, uint16, int32, uint32, float32, float64
7. byte_order: big/little
8. word_order: big/little (quan trong voi 32/64-bit)
9. scale (tuy chon): nhan/chia truoc khi dua vao calc_mode
10. poll_interval_sec: chu ky doc
11. is_active: bat/tat diem do

Rang buoc khuyen nghi:
- Unique theo tram cho bo: (slave_id, function_code, register_address) trong tung model bus.
- Validate slave_id trong khoang hop le (thuong 1..247).
- Validate register_address >= 0.

Anh xa gia tri:
- raw_value: gia tri goc sau khi parse thanh cong tu frame Modbus.
- real_value: gia tri sau quy doi theo calc_mode/weight/noi suy.

## 3.3 Modbus TCP (TCP-1)

Quyet dinh moi (da chot):
- Tach model rieng cho kenh TCP-1:
	- ModbusTcpSensorConfig
- Cho phep dat ten hien thi rieng cho kenh TCP-1:
	- tcp_display_name (vi du: "TCP tong", "TCP nha may")

Bo truong toi thieu cho 1 diem do Modbus TCP:

1. tcp_display_name
2. host/ip
3. port (mac dinh 502)
4. unit_id (tuong duong slave_id)
5. register_address
6. function_code
7. register_type
8. data_type
9. byte_order
10. word_order
11. scale (tuy chon)
12. poll_interval_sec
13. timeout_ms
14. is_active

Rang buoc khuyen nghi:
- Unique theo tram cho bo: (unit_id, function_code, register_address) tren kenh TCP-1.
- Validate host/ip khong rong.
- Validate port trong khoang 1..65535.
- Validate unit_id trong khoang hop le (thuong 1..247).

Anh xa gia tri:
- raw_value: gia tri goc sau khi parse frame Modbus TCP.
- real_value: gia tri sau quy doi theo calc_mode/weight/noi suy.

## 3.4 RS485 Duplex IEC62056 (IEC62056-1)

Kenh nay la nhanh rieng, khong dung chung parser Modbus.
Can co profile cau hinh giao tiep rieng:
- baudrate, parity, stopbits
- meter_address/logical address (neu co)
- protocol_mode theo IEC62056
- mapping OBIS (neu doc theo OBIS code)

Du lieu van dua ve 2 lop:
- SensorConfig: config giao tiep + mapping
- SensorReading: raw_value, real_value, quality, timestamp

## 4) Pham vi da chot

Da chot:
- So luong va nhom kenh co ban tren moi tram.
- Nguyen tac tach rieng kenh IEC62056.

Chua chot (se bo sung sau):
- Cau truc payload tung loai kenh.
- Cong thuc quy doi gia tri theo loai sensor.
- Chu ky poll, timestamp, quality flag.
- Quy tac canh bao va deadband.

## 5) Next step de code model

1. Tao enum ChannelType va ChannelCode.
2. Tao model StationChannel (1 tram - nhieu kenh).
3. Tao model SensorConfig gan vao StationChannel.
4. Tao model SensorReading de luu du lieu theo thoi gian.
5. Tach rieng model config RS485-1 va RS485-2 (co ten bus rieng).
6. Them validation theo tung loai kenh (analog/encoder/DI/modbus/iec62056).

## 6) Luu y bao mat va phan quyen

- Thao tac cau hinh kenh/sensor phai check role theo Profile (5 role).
- UI co the hien nut Add/Edit, nhung POST phai check quyen o backend.
- Khong tin id/object tu client, luon bind theo doi tuong hop le tren server.

---
Cap nhat lan 1: 2026-03-30
Nguon: trao doi nghiep vu ve cau hinh kenh tram trong du an iot_monitor.
