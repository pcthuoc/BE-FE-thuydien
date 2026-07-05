"""
Alert Engine — đánh giá AlertRule mỗi khi có giá trị mới.

Hai chế độ kích hoạt:
  level (Mức): fire liên tục khi điều kiện đúng, nhưng phải cách nhau ít nhất
               cooldown_minutes giữa 2 lần fire.
  edge  (Cạnh): chỉ fire 1 lần khi điều kiện chuyển False→True;
                nếu notify_recovery=True thì cũng fire 1 lần khi True→False.
                Khi điều kiện vẫn đang đúng (không thay đổi), không fire lại.
"""

import logging
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone

logger = logging.getLogger(__name__)


# ── Giao diện công khai ───────────────────────────────────────────────────────

def evaluate_rules_for_sensor(sensor, value: float):
    """Gọi sau khi sensor nhận giá trị mới qua MQTT."""
    from station.models.alert_rule import AlertRule
    with transaction.atomic():
        rules = AlertRule.objects.filter(
            source_type=AlertRule.SOURCE_SENSOR,
            source_sensor=sensor,
            is_active=True,
        ).select_for_update(skip_locked=True)
        for rule in rules:
            _evaluate_rule(rule, value)


def evaluate_rules_for_calc(cv, value: float):
    """Gọi sau khi CalculatedValue được tính lại."""
    from station.models.alert_rule import AlertRule
    with transaction.atomic():
        rules = AlertRule.objects.filter(
            source_type=AlertRule.SOURCE_CALC,
            source_calculated=cv,
            is_active=True,
        ).select_for_update(skip_locked=True)
        for rule in rules:
            _evaluate_rule(rule, value)


# ── Nội bộ ───────────────────────────────────────────────────────────────────

def _check_condition(value: float, condition: str, threshold: float) -> bool:
    ops = {
        ">":  value >  threshold,
        "<":  value <  threshold,
        ">=": value >= threshold,
        "<=": value <= threshold,
        "=":  value == threshold,
    }
    return ops.get(condition, False)


def _evaluate_rule(rule, value: float):
    from station.models.alert_rule import AlertRule
    try:
        fvalue = float(value)
        threshold = float(rule.threshold)
    except (TypeError, ValueError, InvalidOperation):
        logger.warning("[AlertEngine] rule=%s: không thể chuyển giá trị sang số", rule.pk)
        return

    try:
        condition_met = _check_condition(fvalue, rule.condition, threshold)

        if rule.trigger_mode == AlertRule.TRIGGER_EDGE:
            _evaluate_edge(rule, condition_met)
        else:
            _evaluate_level(rule, condition_met)

        # Cập nhật last_state cho cả hai chế độ (dùng cho lần sau)
        AlertRule.objects.filter(pk=rule.pk).update(last_state=condition_met)

    except Exception:
        logger.exception("[AlertEngine] Lỗi khi đánh giá rule=%s", rule.pk)


def _evaluate_edge(rule, condition_met: bool):
    """
    Chế độ Cạnh: chỉ fire khi trạng thái THAY ĐỔI.
    - last_state is None  → lần đầu đánh giá, chỉ ghi nhận, không fire.
    - False → True        → fire cảnh báo.
    - True  → False       → fire phục hồi (nếu notify_recovery=True).
    """
    from station.models.alert_rule import AlertRule
    prev = rule.last_state  # None | True | False

    if prev is None:
        # Lần đầu: chỉ ghi nhận, chưa đủ context để nói "chuyển trạng thái"
        return

    if not prev and condition_met:
        # False → True: điều kiện vừa được kích hoạt
        _fire_alert(rule, recovery=False)
    elif prev and not condition_met and rule.notify_recovery:
        # True → False: điều kiện vừa được phục hồi
        _fire_alert(rule, recovery=True)
    # prev == condition_met: không thay đổi, không làm gì


def _evaluate_level(rule, condition_met: bool):
    """
    Chế độ Mức: fire khi điều kiện đúng, nhưng phải cách nhau cooldown_minutes.
    """
    from station.models.alert_rule import AlertRule
    from datetime import timedelta

    if not condition_met:
        return

    now = timezone.now()
    cooldown = timedelta(minutes=rule.cooldown_minutes)

    if rule.last_fired_at and (now - rule.last_fired_at) < cooldown:
        logger.debug(
            "[AlertEngine] rule=%s còn trong cooldown (%.1f phút / %d phút)",
            rule.pk,
            (now - rule.last_fired_at).total_seconds() / 60,
            rule.cooldown_minutes,
        )
        return

    _fire_alert(rule, recovery=False)
    AlertRule.objects.filter(pk=rule.pk).update(last_fired_at=now)


def _fire_alert(rule, recovery: bool = False):
    """Tạo Notification cho rule."""
    from station.models.notification import Notification

    if recovery:
        title = f"[Phục hồi] {rule.name}"
        message = (
            f"Điều kiện '{rule.name}' đã trở về bình thường.\n"
            f"Ngưỡng: {rule.condition} {rule.threshold}"
        )
        level = Notification.LEVEL_INFO
    else:
        title = f"[{rule.get_level_display()}] {rule.name}"
        message = rule.message
        level = rule.level

    station = rule.get_station()

    try:
        notif = Notification.objects.create(
            title=title,
            message=message,
            level=level,
            station=station,
        )
        logger.info(
            "[AlertEngine] Đã tạo Notification pk=%s cho rule=%s (recovery=%s)",
            notif.pk, rule.pk, recovery,
        )
    except Exception:
        logger.exception("[AlertEngine] Không thể tạo Notification cho rule=%s", rule.pk)
