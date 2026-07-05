from django.db import models


# ==================== BẢNG NỘI SUY VÀ TÍNH TOÁN ====================

# Loại bảng nội suy
TABLE_TYPE_ZV = 'ZV'
TABLE_TYPE_HPQ = 'HPQ'
TABLE_TYPE_ZPQ = 'ZPQ'
TABLE_TYPE_ZAQ = 'ZAQ'
TABLE_TYPE_QZ = 'QZ'
TABLE_TYPE_FFZQ = 'FFZQ'
TABLE_TYPE_ZAOAC = 'ZAoAc'
TABLE_TYPE_QHL = 'QHL'
TABLE_TYPE_QETA = 'QETA'

TABLE_TYPE_CHOICES = (
    (TABLE_TYPE_ZV, 'ZV - Đường cong dung tích hồ chứa'),
    (TABLE_TYPE_HPQ, 'HPQ - Lưu lượng tổ máy theo cột nước'),
    (TABLE_TYPE_ZPQ, 'ZPQ - Lưu lượng tổ máy theo mực nước'),
    (TABLE_TYPE_ZAQ, 'ZAQ - Lưu lượng xả cửa van'),
    (TABLE_TYPE_QZ, 'QZ - Lưu lượng tổ máy theo mực nước kênh xả'),
    (TABLE_TYPE_FFZQ, 'FFZQ - Lưu lượng tràn tự do'),
    (TABLE_TYPE_ZAOAC, 'ZAoAc - Tiêu chuẩn đổi công thức tính tràn'),
    (TABLE_TYPE_QHL, 'QHL - Lưu lượng tổ máy theo tổn thất cột nước'),
    (TABLE_TYPE_QETA, 'QETA - Hiệu suất Eta'),
)

# Phương pháp tính toán
CALC_METHOD_INTERPOLATION = 'interpolation'
CALC_METHOD_FORMULA = 'formula'
CALC_METHOD_DIRECT = 'direct'
CALC_METHOD_BALANCE = 'balance'
CALC_METHOD_MOVING_AVG = 'moving_avg'
CALC_METHOD_SUM = 'sum'
CALC_METHOD_RAINFALL_DELTA = 'rainfall_delta'
CALC_METHOD_RAINFALL_AVG   = 'rainfall_avg'

CALC_METHOD_CHOICES = (
    (CALC_METHOD_INTERPOLATION,  'Nội suy từ bảng'),
    (CALC_METHOD_FORMULA,        'Công thức tính'),
    (CALC_METHOD_DIRECT,         'Trực tiếp từ sensor'),
    (CALC_METHOD_BALANCE,        'Cân bằng nước (Q vào)'),
    (CALC_METHOD_MOVING_AVG,     'Trung bình trượt'),
    (CALC_METHOD_SUM,            'Tổng nhiều CV'),
    (CALC_METHOD_RAINFALL_DELTA, 'Lượng mưa chu kỳ (T - T-1)'),
    (CALC_METHOD_RAINFALL_AVG,   'Mưa lưu vực trung bình N trạm'),
)


class InterpolationTable(models.Model):
    """Bảng nội suy - DÙNG CHUNG cho tất cả trạm"""
    table_type = models.CharField(max_length=20, choices=TABLE_TYPE_CHOICES)
    version = models.CharField(max_length=100, help_text='Nhóm mã, VD: ver1, ver2_XTT_KH')
    name = models.CharField(max_length=200, blank=True, default='', help_text='Tên bảng mô tả')
    description = models.TextField(blank=True, default='')

    # Thời gian hiệu lực
    valid_from = models.DateField(help_text='Thời gian bắt đầu có hiệu lực')
    valid_to = models.DateField(help_text='Thời gian kết thúc hiệu lực')

    # File gốc (nếu import từ file)
    source_file = models.FileField(upload_to='interpolation_tables/', blank=True, null=True)
    uploaded_at = models.DateTimeField(null=True, blank=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-valid_from', 'table_type']
        constraints = [
            models.UniqueConstraint(
                fields=['table_type', 'version'],
                name='unique_table_type_version'
            )
        ]

    def __str__(self):
        return f'{self.get_table_type_display()} - {self.version}'


class InterpolationRow(models.Model):
    """Dòng dữ liệu trong bảng nội suy"""
    table = models.ForeignKey(InterpolationTable, on_delete=models.CASCADE, related_name='rows')

    # Cột X (đầu vào 1) - luôn có
    x_value = models.DecimalField(max_digits=20, decimal_places=6, help_text='Giá trị cột X (Z, H, P...)')

    # Cột Y (đầu vào 2) - có thể null nếu bảng 2 cột
    y_value = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True,
                                  help_text='Giá trị cột Y (A, P...) - cho bảng 3 cột')

    # Cột Z (đầu ra) - kết quả nội suy
    z_value = models.DecimalField(max_digits=20, decimal_places=6, help_text='Giá trị kết quả (V, Q...)')

    class Meta:
        ordering = ['x_value', 'y_value']
        indexes = [
            models.Index(fields=['table', 'x_value']),
        ]

    def __str__(self):
        if self.y_value is not None:
            return f'({self.x_value}, {self.y_value}) → {self.z_value}'
        return f'{self.x_value} → {self.z_value}'
