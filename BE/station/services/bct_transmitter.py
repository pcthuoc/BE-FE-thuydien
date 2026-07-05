"""
Data Transmission Service — Bộ Công Thương (BO_CONG_THUONG)
=============================================================
Giao thức: HTTPS POST form-encoded

Endpoint: https://thuydienvietnam.vn/jaxrs/api/savequantrac

Payload (form fields):
    username  = trans.username
    pass      = trans.password
    datas     = JSON string — mảng các object:
        [
            {
                "key":            "<sub_symbol>",   # ký hiệu phụ của factor
                "thoigian":       "YYYY-MM-DD HH:MM:SS",   # giờ VN
                "value":          <float>,
                "nguon":          "<trans.username>",
                "mathongso":      "<symbol_type>",
                "istinhdungtich": 1 | 0             # 1 nếu MUCNUOC
            },
            ...
        ]

Tất cả factors được gom vào 1 request duy nhất.
"""

import json
import logging
import ssl
import urllib.parse
import urllib.request
from datetime import datetime, timezone as dt_tz, timedelta

logger = logging.getLogger(__name__)

_VN_TZ = dt_tz(timedelta(hours=7))
_DT_FMT = '%Y-%m-%d %H:%M:%S'


def _fmt_dt(dt: datetime) -> str:
    return dt.astimezone(_VN_TZ).strftime(_DT_FMT)


def _send_bct(endpoint_url: str, username: str, password: str,
              datas: list, timeout: int = 15) -> tuple[bool, str]:
    """POST form-encoded lên BCT. Trả về (success, response_text)."""
    payload = {
        'username': username,
        'pass':     password,
        'datas':    json.dumps(datas, ensure_ascii=False, separators=(',', ':')),
    }
    body = urllib.parse.urlencode(payload).encode('utf-8')

    req = urllib.request.Request(endpoint_url.strip(), data=body, method='POST')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    req.add_header('Accept', 'text/plain, */*')

    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
            return True, resp.read().decode('utf-8', errors='replace')
    except Exception as exc:
        return False, str(exc)


def transmit_all(trans, now: datetime | None = None) -> dict:
    """
    Gom tất cả factor active của 1 DataTransmission và gửi trong 1 request.
    Returns: {'ok': int, 'fail': int, 'skip': int, 'details': list}
    """
    from station.models.calculated import CalculatedReading
    from station.models.data_transmission import (
        DataTransmissionSession,
        DataTransmissionLog,
        SESSION_STATUS_SUCCESS,
        SESSION_STATUS_ERROR,
        TRANSMISSION_STATUS_LIVE,
        TRANSMISSION_STATUS_TEST,
    )

    now = now or datetime.now(tz=dt_tz.utc)

    factors = list(
        trans.factors
        .filter(status__in=[TRANSMISSION_STATUS_LIVE, TRANSMISSION_STATUS_TEST])
        .select_related('calculated_value')
    )

    stats = {'ok': 0, 'fail': 0, 'skip': 0, 'details': []}

    if not factors:
        logger.info('[BCT] pk=%d không có factor nào active — bỏ qua', trans.pk)
        return stats

    # ── 1. Thu thập reading ──────────────────────────────────────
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
        transmission=trans,
        scheduled_at=now,
        triggered_by='manual',
        status='pending',
    )

    # ── 3. Log các factor skip ───────────────────────────────────
    for factor, err in skipped:
        logger.warning('[BCT] factor %s skip: %s', factor.symbol, err)
        DataTransmissionLog.objects.create(
            transmission=trans,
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

    # ── 4. Build datas array ─────────────────────────────────────
    datas = []
    for factor, reading in valid:
        datas.append({
            'key':            factor.sub_symbol,
            'thoigian':       _fmt_dt(reading.measured_at),
            'value':          float(reading.result_value),
            'nguon':          trans.username,
            'mathongso':      factor.symbol_type,
            'istinhdungtich': 1 if factor.symbol_type == 'MUCNUOC' else 0,
        })

    # ── 5. Gửi 1 request ────────────────────────────────────────
    logger.info('[BCT] pk=%d — gửi %d factors lên %s', trans.pk, len(datas), trans.endpoint_url)
    success, response = _send_bct(trans.endpoint_url, trans.username, trans.password, datas)
    logger.info('[BCT] pk=%d response: success=%s body=%.200s', trans.pk, success, response)

    # ── 6. Ghi log từng factor ───────────────────────────────────
    for factor, reading in valid:
        DataTransmissionLog.objects.create(
            transmission=trans,
            session=session,
            factor=factor,
            data_timestamp=reading.measured_at,
            value=reading.result_value,
            status='success' if success else 'error',
            error_message='' if success else response,
            response_data=response[:2000],
        )
        stats['details'].append({
            'symbol':  factor.symbol,
            'success': success,
            'value':   float(reading.result_value),
            'error':   '' if success else response,
        })
        if success:
            stats['ok'] += 1
        else:
            stats['fail'] += 1

    # ── 7. Cập nhật session ──────────────────────────────────────
    session.status     = SESSION_STATUS_SUCCESS if success else SESSION_STATUS_ERROR
    session.ok_count   = stats['ok']
    session.fail_count = stats['fail'] + len(skipped)
    session.skip_count = stats['skip']
    session.save(update_fields=['status', 'ok_count', 'fail_count', 'skip_count'])

    return stats
