"""
FTP_02 Data Transmission Service
=================================
Chuẩn: Sở TN&MT — FTP_02

Tên file: MaTinh_KyHieuCongTrinh_KyHieuTram_ThoiGianGui.txt
Nội dung: ThongSoDo<TAB>GiaTri<TAB>DonVi<TAB>ThoiGianDo<TAB>TrangThiet

Ví dụ:
  Tên:      LCa_THUYDIENNAMXAYLUONG3_QUATRAN_20260523133000.txt
  Nội dung: LUULUONG\t12.45\tm3/s\t20260523133000\t00
"""

import ftplib
import io
import logging
from datetime import datetime, timezone as dt_tz, timedelta

logger = logging.getLogger(__name__)

_STATUS_CODE = {
    'live':  '00',
    'test':  '01',
    'error': '02',
}

_DT_FMT = '%Y%m%d%H%M%S'
_VN_TZ  = dt_tz(timedelta(hours=7))


def _fmt_dt(dt: datetime) -> str:
    """Chuyển datetime (aware) → chuỗi yyyyMMddHHmmss giờ VN (UTC+7)."""
    return dt.astimezone(_VN_TZ).strftime(_DT_FMT)


# ── 1. Build nội dung file ────────────────────────────────────────

def build_file_content(factor, reading) -> str:
    """
    Tạo nội dung 1 dòng (kết thúc \\n) theo FTP_02:
        ThongSoDo\\tGiaTri\\tDonVi\\tThoiGianDo\\tTrangThiet
    """
    status_code = _STATUS_CODE.get(factor.status, '00')
    unit        = factor.unit or (
        factor.calculated_value.unit if factor.calculated_value else ''
    )
    value     = float(reading.result_value)
    meas_time = _fmt_dt(reading.measured_at)
    return f"{factor.symbol_type}\t{value}\t{unit}\t{meas_time}\t{status_code}\n"


# ── 2. Build tên file ────────────────────────────────────────────

def build_filename(transmission, factor, now: datetime) -> str:
    """
    MaTinh_KyHieuCongTrinh_KyHieuTram_ThoiGianGui.txt
    """
    ts = _fmt_dt(now)
    return (
        f"{transmission.province_code}"
        f"_{transmission.plant_symbol}"
        f"_{factor.symbol}"
        f"_{ts}.txt"
    )


# ── 3. Upload FTP ────────────────────────────────────────────────

def upload_ftp(
    endpoint_url: str,
    username: str,
    password: str,
    filename: str,
    content: str,
    timeout: int = 15,
) -> tuple[bool, str]:
    """
    Upload 1 file lên FTP server.

    endpoint_url hỗ trợ 2 dạng:
        ftp://host:port/path/to/dir
        host/path/to/dir

    Trả về (success: bool, message: str).
    """
    url = endpoint_url.strip()
    if url.startswith('ftp://'):
        url = url[6:]

    if '/' in url:
        host_port, remote_dir = url.split('/', 1)
    else:
        host_port, remote_dir = url, ''

    if ':' in host_port:
        host, port_str = host_port.rsplit(':', 1)
        try:
            port = int(port_str)
        except ValueError:
            port = 21
    else:
        host, port = host_port, 21

    try:
        with ftplib.FTP(timeout=timeout) as ftp:
            ftp.connect(host, port)
            ftp.login(username or '', password or '')

            # Pave path đến thư mục đích
            if remote_dir:
                for part in remote_dir.strip('/').split('/'):
                    if not part:
                        continue
                    try:
                        ftp.cwd(part)
                    except ftplib.error_perm:
                        ftp.mkd(part)
                        ftp.cwd(part)

            bio = io.BytesIO(content.encode('utf-8'))
            ftp.storbinary(f'STOR {filename}', bio)

        return True, 'OK'
    except Exception as exc:
        return False, str(exc)


# ── 4. Entry point chính ─────────────────────────────────────────

def transmit_ftp02(transmission, now: datetime | None = None) -> dict:
    """
    Gửi tất cả factor active của 1 DataTransmission theo chuẩn FTP_02.
    Mỗi factor → 1 file txt riêng upload lên FTP.

    Returns:
        {
            'ok':    int,
            'fail':  int,
            'skip':  int,
            'files': [{'filename', 'ok', 'error'}, ...],
        }
    """
    from django.utils import timezone as dj_tz
    from station.models.calculated import CalculatedReading
    from station.models.data_transmission import DataTransmissionLog

    now   = now or datetime.now(tz=dt_tz.utc)
    stats = {'ok': 0, 'fail': 0, 'skip': 0, 'files': []}

    factors = (
        transmission.factors
        .filter(status__in=['live', 'test'])
        .select_related('calculated_value')
    )

    if not factors.exists():
        logger.info('[FTP02] %s: không có factor nào — bỏ qua', transmission.name)
        return stats

    for factor in factors:
        cv = factor.calculated_value
        if cv is None:
            stats['skip'] += 1
            logger.warning('[FTP02] factor "%s": chưa gắn CalculatedValue', factor.symbol)
            continue

        reading = (
            CalculatedReading.objects
            .filter(calculated_value=cv)
            .order_by('-measured_at')
            .first()
        )
        if reading is None:
            stats['skip'] += 1
            logger.warning('[FTP02] factor "%s" (%s): không có CalculatedReading', factor.symbol, cv.code)
            continue

        filename = build_filename(transmission, factor, now)
        content  = build_file_content(factor, reading)

        logger.info('[FTP02] Uploading %s | %s', filename, content.strip())

        ok, msg = upload_ftp(
            transmission.endpoint_url,
            transmission.username or '',
            transmission.password or '',
            filename,
            content,
        )

        # Ghi log
        DataTransmissionLog.objects.create(
            transmission   = transmission,
            factor         = factor,
            data_timestamp = reading.measured_at,
            value          = reading.result_value,
            status         = 'success' if ok else 'error',
            error_message  = '' if ok else msg,
            response_data  = filename,
        )

        if ok:
            stats['ok'] += 1
            factor.last_connected_at = now
            factor.save(update_fields=['last_connected_at'])
            logger.info('[FTP02] OK: %s', filename)
        else:
            stats['fail'] += 1
            logger.error('[FTP02] FAIL %s: %s', filename, msg)

        stats['files'].append({
            'filename': filename,
            'value':    float(reading.result_value),
            'ok':       ok,
            'error':    msg if not ok else '',
        })

    # Cập nhật trạng thái DataTransmission
    transmission.last_transmission_at     = dj_tz.now()
    transmission.last_transmission_status = stats['ok'] > 0 and stats['fail'] == 0
    transmission.save(update_fields=['last_transmission_at', 'last_transmission_status'])

    logger.info(
        '[FTP02] %s: ok=%d fail=%d skip=%d',
        transmission.name, stats['ok'], stats['fail'], stats['skip'],
    )
    return stats
