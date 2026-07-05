from django.db import models
from station.models.station import Station
from station.models.calculated import CalculatedValue, StationSensor


# ── Đơn vị tiếp nhận ─────────────────────────────────────────────
RECEIVER_CUC_TNN = 'CUC_TNN'
RECEIVER_TONG_CUC_KTTV = 'TCKTTV'
RECEIVER_SO_TNMT = 'SO_TNMT'
RECEIVER_BO_CONG_THUONG = 'BO_CONG_THUONG'
RECEIVER_CUC_KTTV = 'CUC_KTTV'
RECEIVER_SO_NNMT_QNAM = 'SO_NNMT_QNAM'
RECEIVER_SO_NNMT_LD = 'SO_NNMT_LD'
RECEIVER_SO_NNMT_YB = 'SO_NNMT_YB'
RECEIVER_SO_NNMT_HG = 'SO_NNMT_HG'
RECEIVER_PCTT_BINH_DINH = 'PCTT_BINH_DINH'
RECEIVER_SO_NNMT_FTP03 = 'SO_NNMT_FTP03'
RECEIVER_SO_NNMT_EMAIL_NA = 'SO_NNMT_EMAIL_NA'
RECEIVER_SO_NNMT_NA = 'SO_NNMT_NA'
RECEIVER_SO_NNMT_SL = 'SO_NNMT_SL'
RECEIVER_VRAIN = 'VRAIN'
RECEIVER_OTHER = 'OTHER'

RECEIVER_CHOICES = (
    (RECEIVER_CUC_TNN, 'Cục Quản lý Tài nguyên nước'),
    (RECEIVER_TONG_CUC_KTTV, 'Tổng cục KTTV'),
    (RECEIVER_SO_TNMT, 'Sở TN&MT'),
    (RECEIVER_BO_CONG_THUONG, 'Bộ Công Thương'),
    (RECEIVER_CUC_KTTV, 'Cục Khí tượng Thủy văn'),
    (RECEIVER_SO_NNMT_QNAM, 'Sở NN&MT tỉnh Quảng Nam'),
    (RECEIVER_SO_NNMT_LD, 'Sở NN&MT tỉnh Lâm Đồng'),
    (RECEIVER_SO_NNMT_YB, 'Sở NN&MT tỉnh Yên Bái'),
    (RECEIVER_SO_NNMT_HG, 'Sở NN&MT tỉnh Hà Giang'),
    (RECEIVER_PCTT_BINH_DINH, 'Ban chỉ huy PCTT tỉnh Bình Định'),
    (RECEIVER_SO_NNMT_FTP03, 'Sở NN&MT (FTP03)'),
    (RECEIVER_SO_NNMT_EMAIL_NA, 'Sở NN&MT tỉnh Nghệ An (Email)'),
    (RECEIVER_SO_NNMT_NA, 'Sở NN&MT tỉnh Nghệ An'),
    (RECEIVER_SO_NNMT_SL, 'Sở NN&MT tỉnh Sơn La'),
    (RECEIVER_VRAIN, 'VRain'),
    (RECEIVER_OTHER, 'Khác'),
)

# ── Trạng thái truyền yếu tố ─────────────────────────────────────
TRANSMISSION_STATUS_LIVE = 'live'
TRANSMISSION_STATUS_TEST = 'test'
TRANSMISSION_STATUS_ERROR = 'error'

TRANSMISSION_STATUS_CHOICES = (
    (TRANSMISSION_STATUS_LIVE, 'Truyền thực'),
    (TRANSMISSION_STATUS_TEST, 'Truyền thử'),
    (TRANSMISSION_STATUS_ERROR, 'Lỗi thiết bị'),
)

# ── Loại ký hiệu theo chuẩn KTTV/TNN ───────────────────────────
SYMBOL_TYPE_LUONGMUA = 'LUONGMUA'
SYMBOL_TYPE_MUCNUOC = 'MUCNUOC'
SYMBOL_TYPE_LUULUONG = 'LUULUONG'
SYMBOL_TYPE_LUULUONGVAO = 'LUULUONGVAO'
SYMBOL_TYPE_LUULUONGVAODUBAO = 'LUULUONGVAODUBAO'
SYMBOL_TYPE_DUNGTICH = 'DUNGTICH'
SYMBOL_TYPE_CONGSUAT = 'CONGSUAT'
SYMBOL_TYPE_SANLUONG = 'SANLUONG'
SYMBOL_TYPE_MUCNUOCDUBAO = 'MUCNUOCDUBAO'
SYMBOL_TYPE_OTHER = 'OTHER'

SYMBOL_TYPE_CHOICES = (
    (SYMBOL_TYPE_LUONGMUA, 'LUONGMUA - Lượng mưa'),
    (SYMBOL_TYPE_MUCNUOC, 'MUCNUOC - Mực nước'),
    (SYMBOL_TYPE_MUCNUOCDUBAO, 'MUCNUOCDUBAO - Mực nước dự báo'),
    (SYMBOL_TYPE_LUULUONG, 'LUULUONG - Lưu lượng'),
    (SYMBOL_TYPE_LUULUONGVAO, 'LUULUONGVAO - Lưu lượng vào'),
    (SYMBOL_TYPE_LUULUONGVAODUBAO, 'LUULUONGVAODUBAO - LLvào dự báo'),
    (SYMBOL_TYPE_DUNGTICH, 'DUNGTICH - Dung tích'),
    (SYMBOL_TYPE_CONGSUAT, 'CONGSUAT - Công suất'),
    (SYMBOL_TYPE_SANLUONG, 'SANLUONG - Sản lượng'),
    (SYMBOL_TYPE_OTHER, 'OTHER - Khác'),
)

# ── Kiểu dữ liệu ────────────────────────────────────────────────
DATA_FORMAT_CALCULATION = 'calculation'
DATA_FORMAT_OBSERVATION = 'observation'

DATA_FORMAT_CHOICES = (
    (DATA_FORMAT_CALCULATION, 'Dữ liệu tính toán'),
    (DATA_FORMAT_OBSERVATION, 'Quan trắc'),
)

# ── Đối tượng truyền ─────────────────────────────────────────────
TRANS_OBJ_HO_CHUA = 'HO_CHUA'
TRANS_OBJ_HA_LUU = 'HA_LUU'
TRANS_OBJ_H1 = 'H1'
TRANS_OBJ_H2 = 'H2'
TRANS_OBJ_TRAN_TU_DO = 'TRAN_TU_DO'
TRANS_OBJ_XTT = 'XTT'
TRANS_OBJ_Q = 'Q'

TRANS_OBJ_CHOICES = (
    (TRANS_OBJ_HO_CHUA, 'Hồ chứa'),
    (TRANS_OBJ_HA_LUU, 'Hạ lưu'),
    (TRANS_OBJ_H1, 'H1'),
    (TRANS_OBJ_H2, 'H2'),
    (TRANS_OBJ_TRAN_TU_DO, 'Tràn tự do'),
    (TRANS_OBJ_XTT, 'XTT'),
    (TRANS_OBJ_Q, 'Q phát (tổng tổ máy H1+H2+...)'),
)

# Mapping: symbol_type → đối tượng cho phép chọn
SYMBOL_TYPE_OBJ_MAP = {
    'LUULUONG':          ['HA_LUU', 'H1', 'H2', 'TRAN_TU_DO', 'XTT', 'Q'],
    'LUULUONGVAO':       ['HO_CHUA', 'HA_LUU'],
    'LUULUONGVAODUBAO':  ['HO_CHUA', 'HA_LUU'],
    'MUCNUOC':           ['HO_CHUA', 'HA_LUU'],
    'MUCNUOCDUBAO':      ['HO_CHUA', 'HA_LUU'],
    'DUNGTICH':          ['HO_CHUA', 'HA_LUU'],
    'LUONGMUA':          [],  # chọn từ StationSensor
}

# ── Tự động map (symbol_type, transmission_object) → CalculatedValue.code ──
# Dùng để auto-gán calculated_value khi lưu factor (không cần chọn tay)
OBJ_TYPE_TO_CV_CODE = {
    ('LUULUONG',         'H1'):         'Q_H1',
    ('LUULUONG',         'H2'):         'Q_H2',
    ('LUULUONG',         'TRAN_TU_DO'): 'Q_tran_td',
    ('LUULUONG',         'XTT'):        'Q_XTT_tt',
    ('LUULUONG',         'Q'):          'Q_phat',
    ('LUULUONG',         'HA_LUU'):     'Q_haluu',
    ('LUULUONGVAO',      'HO_CHUA'):    'Q_vao_ho',
    ('LUULUONGVAO',      'HA_LUU'):     'Q_haluu',
    ('LUULUONGVAODUBAO', 'HO_CHUA'):    'Q_vao_dubao',
    ('MUCNUOC',          'HO_CHUA'):    'Z_ho',
    ('MUCNUOC',          'HA_LUU'):     'Z_haluu',
    ('MUCNUOCDUBAO',     'HO_CHUA'):    'Z_ho_dubao',
    ('MUCNUOCDUBAO',     'HA_LUU'):     'Z_haluu_dubao',
    ('DUNGTICH',         'HO_CHUA'):    'V_ho',
    ('DUNGTICH',         'HA_LUU'):     'V_haluu',
}

# ── Loại yếu tố (TT17/2021, NĐ48, NĐ114) ───────────────────────
FACTOR_TYPE_Z_TL = 'Z_TL'          # Mực nước thượng lưu
FACTOR_TYPE_Z_HL = 'Z_HL'          # Mực nước hạ lưu
FACTOR_TYPE_Q_DEN = 'Q_DEN'        # Lưu lượng đến hồ
FACTOR_TYPE_Q_XA = 'Q_XA'          # Lưu lượng xả qua nhà máy
FACTOR_TYPE_Q_TRAN = 'Q_TRAN'      # Lưu lượng xả tràn
FACTOR_TYPE_Q_DAY = 'Q_DAY'        # Lưu lượng xả cửa đáy
FACTOR_TYPE_Q_XA_TONG = 'Q_XA_TONG'  # Lưu lượng xả tổng
FACTOR_TYPE_RAIN = 'RAIN'          # Lượng mưa
FACTOR_TYPE_P = 'P'                # Công suất
FACTOR_TYPE_V = 'V'                # Dung tích hồ
FACTOR_TYPE_A = 'A'                # Sản lượng điện
FACTOR_TYPE_OTHER = 'OTHER'        # Khác

FACTOR_TYPE_CHOICES = (
    (FACTOR_TYPE_Z_TL, 'Mực nước thượng lưu'),
    (FACTOR_TYPE_Z_HL, 'Mực nước hạ lưu'),
    (FACTOR_TYPE_Q_DEN, 'Lưu lượng đến hồ'),
    (FACTOR_TYPE_Q_XA, 'Lưu lượng xả qua nhà máy'),
    (FACTOR_TYPE_Q_TRAN, 'Lưu lượng xả tràn'),
    (FACTOR_TYPE_Q_DAY, 'Lưu lượng xả cửa đáy'),
    (FACTOR_TYPE_Q_XA_TONG, 'Lưu lượng xả tổng'),
    (FACTOR_TYPE_RAIN, 'Lượng mưa'),
    (FACTOR_TYPE_P, 'Công suất'),
    (FACTOR_TYPE_V, 'Dung tích hồ'),
    (FACTOR_TYPE_A, 'Sản lượng điện'),
    (FACTOR_TYPE_OTHER, 'Khác'),
)

# ── Loại dữ liệu ─────────────────────────────────────────────────
DATA_TYPE_INSTANT = 'instant'       # Tức thời
DATA_TYPE_AVERAGE = 'average'       # Trung bình
DATA_TYPE_MAX = 'max'               # Cực đại
DATA_TYPE_MIN = 'min'               # Cực tiểu
DATA_TYPE_ACCUMULATED = 'accumulated'  # Tích lũy

DATA_TYPE_CHOICES = (
    (DATA_TYPE_INSTANT, 'Tức thời'),
    (DATA_TYPE_AVERAGE, 'Trung bình'),
    (DATA_TYPE_MAX, 'Cực đại'),
    (DATA_TYPE_MIN, 'Cực tiểu'),
    (DATA_TYPE_ACCUMULATED, 'Tích lũy'),
)

# ── Trạng thái log ───────────────────────────────────────────────
LOG_STATUS_SUCCESS = 'success'
LOG_STATUS_ERROR = 'error'
LOG_STATUS_PENDING = 'pending'

LOG_STATUS_CHOICES = (
    (LOG_STATUS_SUCCESS, 'Thành công'),
    (LOG_STATUS_ERROR, 'Lỗi'),
    (LOG_STATUS_PENDING, 'Đang gửi'),
)

# ── Trạng thái phiên truyền ─────────────────────────────────────
SESSION_STATUS_PENDING = 'pending'
SESSION_STATUS_SUCCESS = 'success'
SESSION_STATUS_PARTIAL = 'partial'
SESSION_STATUS_ERROR   = 'error'

SESSION_STATUS_CHOICES = (
    (SESSION_STATUS_PENDING, 'Đang xử lý'),
    (SESSION_STATUS_SUCCESS, 'Thành công'),
    (SESSION_STATUS_PARTIAL, 'Một phần'),
    (SESSION_STATUS_ERROR,   'Lỗi'),
)


# ══════════════════════════════════════════════════════════════════
# Model: DataTransmission
# ══════════════════════════════════════════════════════════════════

class DataTransmission(models.Model):
    """Cấu hình truyền dữ liệu tới các đơn vị nhận"""
    station = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='transmissions')
    name = models.CharField(max_length=200, help_text='Tên đơn vị cần truyền dữ liệu')
    receiver_type = models.CharField(max_length=32, choices=RECEIVER_CHOICES)
    province_code = models.CharField(max_length=10, help_text='Mã tỉnh (VD: LCa cho Lào Cai)')
    plant_symbol = models.CharField(max_length=100, help_text='Ký hiệu thủy điện (từ giấy phép)')
    endpoint_url = models.CharField(max_length=500, help_text='Đường dẫn FTP/API')
    username = models.CharField(max_length=100, blank=True, default='')
    password = models.CharField(max_length=200, blank=True, default='')
    interval_minutes = models.PositiveIntegerField(default=15, help_text='Tần suất truyền (phút)')
    delay_minutes = models.PositiveIntegerField(default=0, help_text='Thời gian trễ (phút)')
    is_active = models.BooleanField(default=True)
    last_transmission_at = models.DateTimeField(null=True, blank=True)
    last_transmission_status = models.BooleanField(default=True, help_text='True = success, False = failed')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Cấu hình truyền dữ liệu'
        verbose_name_plural = 'Cấu hình truyền dữ liệu'

    def __str__(self):
        return f'{self.station.name} → {self.get_receiver_type_display()}'


# ══════════════════════════════════════════════════════════════════
# Model: DataTransmissionFactor
# ══════════════════════════════════════════════════════════════════

class DataTransmissionFactor(models.Model):
    """Yếu tố truyền dữ liệu — ánh xạ loại yếu tố với nguồn sensor/calculated"""
    transmission = models.ForeignKey(
        DataTransmission, on_delete=models.CASCADE, related_name='factors',
    )
    factor_type = models.CharField(max_length=20, choices=FACTOR_TYPE_CHOICES)
    calculated_value = models.ForeignKey(
        CalculatedValue, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='transmission_factors',
        help_text='Nguồn từ giá trị tính toán',
    )
    station_sensor = models.ForeignKey(
        StationSensor, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='transmission_factors',
        help_text='Nguồn trực tiếp từ cảm biến trạm',
    )
    data_type = models.CharField(
        max_length=20, choices=DATA_TYPE_CHOICES, default=DATA_TYPE_INSTANT,
    )
    status = models.CharField(
        max_length=10, choices=TRANSMISSION_STATUS_CHOICES,
        default=TRANSMISSION_STATUS_TEST,
    )

    # ── Thông tin ký hiệu theo chuẩn đơn vị nhận ───────────────
    symbol = models.CharField(
        max_length=100, blank=True, default='',
        help_text='Ký hiệu yếu tố theo quy ước đơn vị nhận (VD: Tramdomua1, DCTT)',
    )
    symbol_type = models.CharField(
        max_length=30, choices=SYMBOL_TYPE_CHOICES, blank=True, default='',
        help_text='Loại ký hiệu chuẩn (LUONGMUA, MUCNUOC, LUULUONG...)',
    )
    sub_symbol = models.CharField(
        max_length=50, blank=True, default='',
        help_text='Ký hiệu phụ (VD: R, HTL, HHL)',
    )
    unit = models.CharField(
        max_length=20, blank=True, default='',
        help_text='Đơn vị đo (VD: m³/s, m, mm)',
    )
    data_format = models.CharField(
        max_length=20, choices=DATA_FORMAT_CHOICES, blank=True, default='',
        help_text='Kiểu dữ liệu (calculation / observation)',
    )
    transmission_objects = models.JSONField(
        default=list, blank=True,
        help_text='Danh sách đối tượng truyền (HO_CHUA, HA_LUU, H1, H2, TRAN_TU_DO, XTT)',
    )
    longitude = models.DecimalField(
        max_digits=12, decimal_places=4, null=True, blank=True,
        help_text='Kinh độ (dạng độ thập phân × 10000, VD: 1041813 = 104.1813°)',
    )
    latitude = models.DecimalField(
        max_digits=12, decimal_places=4, null=True, blank=True,
        help_text='Vĩ độ (dạng độ thập phân × 10000, VD: 219347 = 21.9347°)',
    )
    last_connected_at = models.DateTimeField(
        null=True, blank=True,
        help_text='Thời điểm kết nối/truyền thành công gần nhất cho yếu tố này',
    )

    class Meta:
        ordering = ['factor_type']
        verbose_name = 'Yếu tố truyền'
        verbose_name_plural = 'Yếu tố truyền'

    def __str__(self):
        return f'{self.transmission.name} - {self.get_factor_type_display()}'

    @property
    def transmission_objects_json(self):
        import json
        return json.dumps(self.transmission_objects or [])


# ══════════════════════════════════════════════════════════════════
# Model: DataTransmissionSession
# ══════════════════════════════════════════════════════════════════

class DataTransmissionSession(models.Model):
    """Phiên truyền — nhóm tất cả factor logs của 1 lần chạy transmit_all."""
    transmission = models.ForeignKey(
        DataTransmission, on_delete=models.CASCADE, related_name='sessions',
    )
    scheduled_at = models.DateTimeField(help_text='Thời điểm theo lịch (now khi gọi)')
    triggered_by = models.CharField(
        max_length=10, default='auto',
        help_text="'auto' (Celery Beat) hoặc 'manual' (retry thủ công)",
    )
    status = models.CharField(
        max_length=10, choices=SESSION_STATUS_CHOICES, default=SESSION_STATUS_PENDING,
    )
    ok_count   = models.PositiveIntegerField(default=0)
    fail_count = models.PositiveIntegerField(default=0)
    skip_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_at']
        verbose_name = 'Phiên truyền dữ liệu'
        verbose_name_plural = 'Phiên truyền dữ liệu'
        indexes = [
            models.Index(fields=['transmission', '-scheduled_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f'{self.transmission.name} | {self.scheduled_at:%d/%m/%Y %H:%M} | {self.status}'


# ══════════════════════════════════════════════════════════════════
# Model: DataTransmissionLog
# ══════════════════════════════════════════════════════════════════

class DataTransmissionLog(models.Model):
    """Log truyền dữ liệu — ghi lại kết quả mỗi lần gửi"""
    transmission = models.ForeignKey(
        DataTransmission, on_delete=models.CASCADE, related_name='logs',
    )
    session = models.ForeignKey(
        DataTransmissionSession, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='logs',
    )
    factor = models.ForeignKey(
        DataTransmissionFactor, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='logs',
    )
    data_timestamp = models.DateTimeField(help_text='Thời điểm dữ liệu')
    value = models.DecimalField(
        max_digits=18, decimal_places=4, null=True, blank=True,
    )
    status = models.CharField(
        max_length=10, choices=LOG_STATUS_CHOICES, default=LOG_STATUS_PENDING,
    )
    error_message = models.TextField(blank=True, default='')
    response_data = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_timestamp', '-created_at']
        verbose_name = 'Log truyền dữ liệu'
        verbose_name_plural = 'Log truyền dữ liệu'
        indexes = [
            models.Index(fields=['transmission', '-data_timestamp']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f'{self.transmission.name} | {self.data_timestamp:%d/%m/%Y %H:%M} | {self.status}'