"""
Data Transmission Service — Sở TN&MT (SO_TNMT)
================================================
Giao thức WebService (HTTPS GET ?DATA={json})
Chuẩn: WebService_03 (nhiều trạm, nhiều thông số — 1 request/công trình)

Cấu trúc JSON gửi đi:
    {
        "MaTinh":           "LCa",
        "KyHieuCongTrinh":  "THUYDIENNAMXAYLUONG3",
        "ThoiGianGui":      "20260520123000",
        "NoiDung": [
            ["THUONGLUU", "MUCNUOC", 965.324, "m", "20260520120000", "00"],
            ["DCTT",      "LUULUONG", 10.5,    "m\u00b3/s", "20260520120000", "00"]
        ]
    }
Lưu ý: GiaTriDo là Double, còn lại tất cả là String.

Status code:
    "00" = đang đo (live)
    "01" = hiệu chuẩn (test)
    "02" = báo lỗi thiết bị (error)
"""

import json
import logging
import urllib.parse
import urllib.request
import ssl
from datetime import datetime, timezone as dt_tz, timedelta

logger = logging.getLogger(__name__)

# Map trạng thái factor → mã trạng thái theo chuẩn TNN
_STATUS_CODE = {
    'live':  '00',
    'test':  '01',
    'error': '02',
}

_DT_FMT = '%Y%m%d%H%M%S'   # yyyyMMddHHmmss


def _fmt_dt(dt: datetime) -> str:
    """Chuyển datetime (aware) sang chuỗi yyyyMMddHHmmss giờ VN (UTC+7)."""
    local = dt.astimezone(dt_tz(timedelta(hours=7)))
    return local.strftime(_DT_FMT)



def _send_webservice(endpoint_url: str, payload: dict,
                     username: str, password: str, timeout: int = 15) -> tuple[bool, str]:
    """
    Gửi payload JSON lên WebService qua HTTPS GET ?DATA={json_encoded}.
    Trả về (success: bool, response_text: str).
    """
    json_str = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
    encoded  = urllib.parse.quote(json_str, safe='')
    # endpoint_url đã kết thúc bằng "?DATA=" → nối thẳng
    url      = f"{endpoint_url}{encoded}"

    req = urllib.request.Request(url, method='GET')

    # Basic Auth nếu có username
    if username and password:
        import base64
        creds = base64.b64encode(f"{username}:{password}".encode()).decode()
        req.add_header('Authorization', f'Basic {creds}')

    req.add_header('Accept', 'application/json')

    # Bỏ qua SSL verify nếu cần (server nội bộ tự ký)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
            body = resp.read().decode('utf-8', errors='replace')
            return True, body
    except Exception as exc:
        return False, str(exc)


def transmit_factor(factor, now: datetime | None = None, session=None) -> dict:
    """
    Đọc CalculatedReading mới nhất cho 1 factor và gửi lên WebService.

    Returns:
        {
            'success': bool,
            'value': float | None,
            'data_timestamp': datetime | None,
            'response': str,
            'error': str,
        }
    """
    from station.models.calculated import CalculatedReading
    from station.models.data_transmission import DataTransmissionLog

    trans = factor.transmission
    now   = now or datetime.now(tz=dt_tz.utc)

    result = {
        'success': False,
        'value': None,
        'data_timestamp': None,
        'response': '',
        'error': '',
    }

    # ── 1. Lấy reading mới nhất ──────────────────────────────────────
    cv = factor.calculated_value
    if cv is None:
        result['error'] = 'Factor chưa có CalculatedValue'
        logger.warning('[Transmitter] factor %s: %s', factor.symbol, result['error'])
        return result

    reading = (
        CalculatedReading.objects
        .filter(calculated_value=cv)
        .order_by('-measured_at')
        .first()
    )
    if reading is None:
        result['error'] = f'Không có CalculatedReading cho {cv.code}'
        logger.warning('[Transmitter] factor %s: %s', factor.symbol, result['error'])
        return result

    result['value']          = float(reading.result_value)
    result['data_timestamp'] = reading.measured_at

    # ── 2. Build payload theo WebService_03 ──────────────────────────
    status_code = _STATUS_CODE.get(factor.status, '00')
    unit        = factor.unit or (cv.unit or '')

    payload = {
        'MaTinh':          trans.province_code,
        'KyHieuCongTrinh': trans.plant_symbol,
        'ThoiGianGui':     _fmt_dt(now),
        'NoiDung': [
            [factor.symbol, factor.symbol_type, float(reading.result_value), unit, _fmt_dt(reading.measured_at), status_code]
        ],
    }

    logger.info(
        '[Transmitter] Gửi: %s/%s/%s → %s',
        trans.province_code, trans.plant_symbol, factor.symbol, payload['NoiDung'],
    )

    # ── 3. Gửi lên server ────────────────────────────────────────────
    ok, response = _send_webservice(
        trans.endpoint_url,
        payload,
        trans.username or '',
        trans.password or '',
    )
    result['success']  = ok
    result['response'] = response

    if not ok:
        result['error'] = response
        logger.error(
            '[Transmitter] FAIL %s/%s: %s', trans.plant_symbol, factor.symbol, response,
        )

    # ── 4. Ghi log ───────────────────────────────────────────────────
    log_status = 'success' if ok else 'error'
    DataTransmissionLog.objects.create(
        transmission   = trans,
        session        = session,
        factor         = factor,
        data_timestamp = reading.measured_at,
        value          = reading.result_value,
        status         = log_status,
        error_message  = result['error'],
        response_data  = response[:2000],   # tránh blob quá lớn
    )

    # ── 5. Cập nhật last_connected_at của factor ─────────────────────
    if ok:
        factor.last_connected_at = now
        factor.save(update_fields=['last_connected_at'])

    return result


def transmit_all(transmission, now: datetime | None = None, triggered_by: str = 'auto') -> dict:
    """
    Gửi 1 request WebService_03 gộp tất cả factor của công trình.
    Tạo DataTransmissionSession gom nhóm tất cả log của phiên này.
    Cập nhật last_transmission_at và last_transmission_status.

    Returns:
        {'ok': int, 'fail': int, 'skip': int, 'details': [...]}
    """
    from django.utils import timezone
    from station.models.calculated import CalculatedReading
    from station.models.data_transmission import (
        DataTransmissionSession,
        DataTransmissionLog,
        SESSION_STATUS_SUCCESS, SESSION_STATUS_PARTIAL, SESSION_STATUS_ERROR,
    )

    now   = now or datetime.now(tz=dt_tz.utc)
    stats = {'ok': 0, 'fail': 0, 'skip': 0, 'details': []}

    factors = list(transmission.factors.filter(status__in=['live', 'test']).select_related(
        'calculated_value',
    ))

    if not factors:
        logger.info('[Transmitter] %s: không có factor nào — bỏ qua', transmission.name)
        return stats

    # ── 1. Thu thập reading cho từng factor ─────────────────────
    valid   = []   # (factor, reading)
    skipped = []   # (factor, err_msg)

    for factor in factors:
        cv = factor.calculated_value
        if cv is None:
            skipped.append((factor, 'Chưa có CalculatedValue'))
            continue
        reading = (
            CalculatedReading.objects
            .filter(calculated_value=cv)
            .order_by('-measured_at')
            .first()
        )
        if reading is None:
            skipped.append((factor, f'Không có reading cho {cv.code}'))
            continue
        valid.append((factor, reading))

    stats['skip'] = len(skipped)

    # ── 2. Tạo session ───────────────────────────────────────────
    session = DataTransmissionSession.objects.create(
        transmission=transmission,
        scheduled_at=now,
        triggered_by=triggered_by,
        status='pending',
    )

    # Ghi log skip
    for factor, err in skipped:
        logger.warning('[Transmitter] factor %s skip: %s', factor.symbol, err)
        DataTransmissionLog.objects.create(
            transmission=transmission,
            session=session,
            factor=factor,
            data_timestamp=now,
            value=None,
            status='error',
            error_message=err,
            response_data='',
        )

    if not valid:
        session.status     = SESSION_STATUS_ERROR
        session.fail_count = len(skipped)
        session.save(update_fields=['status', 'fail_count'])
        return stats

    # ── 3. Build 1 payload gộp — WebService_03 ──────────────────
    noidung = []
    for factor, reading in valid:
        status_code = _STATUS_CODE.get(factor.status, '00')
        unit        = factor.unit or (factor.calculated_value.unit or '')
        noidung.append(
            [factor.symbol, factor.symbol_type, float(reading.result_value), unit,
             _fmt_dt(reading.measured_at), status_code]
        )

    payload = {
        'MaTinh':          transmission.province_code,
        'KyHieuCongTrinh': transmission.plant_symbol,
        'ThoiGianGui':     _fmt_dt(now),
        'NoiDung':         noidung,
    }
    logger.info(
        '[Transmitter] %s — gửi %d factors, NoiDung=%s',
        transmission.name, len(noidung), noidung,
    )

    # ── 4. Gửi 1 request duy nhất (WebService_03) ────────────────
    ok, response = _send_webservice(
        transmission.endpoint_url,
        payload,
        transmission.username or '',
        transmission.password or '',
    )
    logger.info('[Transmitter] response: ok=%s body=%.200s', ok, response)

    # ── 5. Ghi log từng factor (cùng kết quả) ────────────────────
    for factor, reading in valid:
        DataTransmissionLog.objects.create(
            transmission=transmission,
            session=session,
            factor=factor,
            data_timestamp=reading.measured_at,
            value=reading.result_value,
            status='success' if ok else 'error',
            error_message='' if ok else response,
            response_data=response[:2000],
        )
        if ok:
            stats['ok'] += 1
            factor.last_connected_at = now
            factor.save(update_fields=['last_connected_at'])
        else:
            stats['fail'] += 1
        stats['details'].append({
            'symbol':  factor.symbol,
            'success': ok,
            'value':   float(reading.result_value),
            'error':   '' if ok else response,
        })

    # ── 6. Cập nhật session ──────────────────────────────────────
    if stats['fail'] == 0 and stats['ok'] > 0:
        session_status = SESSION_STATUS_SUCCESS
    elif stats['ok'] > 0:
        session_status = SESSION_STATUS_PARTIAL
    else:
        session_status = SESSION_STATUS_ERROR

    session.status     = session_status
    session.ok_count   = stats['ok']
    session.fail_count = stats['fail'] + len(skipped)
    session.skip_count = stats['skip']
    session.save(update_fields=['status', 'ok_count', 'fail_count', 'skip_count'])

    # ── 7. Cập nhật trạng thái transmission ──────────────────────
    transmission.last_transmission_at     = timezone.now()
    transmission.last_transmission_status = ok and stats['fail'] == 0
    transmission.save(update_fields=['last_transmission_at', 'last_transmission_status'])

    logger.info(
        '[Transmitter] %s xong: ok=%d fail=%d skip=%d session=%d',
        transmission.name, stats['ok'], stats['fail'], stats['skip'], session.pk,
    )
    return stats
