from station.models.notification import Notification, NotificationRead


def notifications(request):
    """Inject unread count + latest notifications into every template."""
    if not request.user.is_authenticated:
        return {}

    read_ids = set(
        NotificationRead.objects.filter(user=request.user)
        .values_list("notification_id", flat=True)
    )
    latest = list(Notification.objects.exclude(pk__in=read_ids).order_by('-created_at')[:5])
    for n in latest:
        n.is_read = False

    unread_count = Notification.objects.exclude(pk__in=read_ids).count()

    return {
        "nav_notifications": latest,
        "nav_unread_count": unread_count,
    }
