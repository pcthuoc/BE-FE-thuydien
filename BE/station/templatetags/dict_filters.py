from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Lấy giá trị từ dict trong template: {{ my_dict|get_item:key }}"""
    return dictionary.get(key)


@register.filter
def count_active(transmissions):
    """Đếm số transmission đang hoạt động (is_active=True)."""
    try:
        return sum(1 for t in transmissions if getattr(t, "is_active", False))
    except Exception:
        return 0


@register.filter
def count_ok(transmissions):
    """Đếm số transmission đang hoạt động VÀ truyền thành công."""
    try:
        return sum(
            1
            for t in transmissions
            if getattr(t, "is_active", False)
            and getattr(t, "last_transmission_status", False)
        )
    except Exception:
        return 0


@register.filter
def count_err(transmissions):
    """Đếm số transmission đang hoạt động NHƯNG truyền lỗi."""
    try:
        return sum(
            1
            for t in transmissions
            if getattr(t, "is_active", False)
            and not getattr(t, "last_transmission_status", False)
        )
    except Exception:
        return 0
