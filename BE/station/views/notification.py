from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.utils import timezone
from django.views import View
from django.views.generic import ListView

from station.models.notification import Notification, NotificationRead


class NotificationListView(LoginRequiredMixin, ListView):
    """Trang danh sách thông báo."""
    template_name = "notification/list.html"
    context_object_name = "notifications"
    paginate_by = 20

    def get_queryset(self):
        qs = Notification.objects.all()
        read_ids = NotificationRead.objects.filter(
            user=self.request.user,
        ).values_list("notification_id", flat=True)
        # annotate is_read in Python (simpler than subquery here)
        notifications = []
        for n in qs:
            n.is_read = n.pk in read_ids
            notifications.append(n)
        return notifications

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["segment"] = "notifications"
        context["unread_count"] = Notification.objects.exclude(
            reads__user=self.request.user,
        ).count()
        return context


class NotificationMarkReadView(LoginRequiredMixin, View):
    """Đánh dấu 1 thông báo đã đọc."""

    def post(self, request, pk):
        NotificationRead.objects.get_or_create(
            notification_id=pk, user=request.user,
        )
        return JsonResponse({"status": "ok"})


class NotificationMarkAllReadView(LoginRequiredMixin, View):
    """Đánh dấu tất cả thông báo đã đọc."""

    def post(self, request):
        unread = Notification.objects.exclude(
            reads__user=request.user,
        )
        reads = [
            NotificationRead(notification=n, user=request.user)
            for n in unread
        ]
        NotificationRead.objects.bulk_create(reads, ignore_conflicts=True)
        return JsonResponse({"status": "ok", "count": len(reads)})


class NotificationDropdownApiView(LoginRequiredMixin, View):
    """API trả JSON cho dropdown thông báo (5 mới nhất chưa đọc)."""

    def get(self, request):
        from django.utils.timesince import timesince
        read_ids = set(
            NotificationRead.objects.filter(user=request.user)
            .values_list("notification_id", flat=True)
        )
        latest = Notification.objects.exclude(pk__in=read_ids).order_by('-created_at')[:5]
        unread_count = Notification.objects.exclude(pk__in=read_ids).count()

        items = []
        for n in latest:
            items.append({
                "id": n.pk,
                "title": n.title,
                "message": n.message,
                "level": n.level,
                "time_ago": timesince(n.created_at) + " trước",
            })
        return JsonResponse({"notifications": items, "unread_count": unread_count})
