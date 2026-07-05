from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    # ── Role hierarchy ──────────────────────────────────
    # admin > manager > engineer > operator > viewer > banned
    ROLE_ADMIN = 'admin'
    ROLE_MANAGER = 'manager'
    ROLE_ENGINEER = 'engineer'
    ROLE_OPERATOR = 'operator'
    ROLE_VIEWER = 'viewer'

    ROLE_CHOICES = [
        (ROLE_ADMIN, 'Quản trị viên'),
        (ROLE_MANAGER, 'Quản lý nhà máy'),
        (ROLE_ENGINEER, 'Kỹ sư vận hành'),
        (ROLE_OPERATOR, 'Nhân viên vận hành'),
        (ROLE_VIEWER, 'Người xem'),
    ]

    ROLE_HIERARCHY = {
        ROLE_ADMIN: 5,
        ROLE_MANAGER: 4,
        ROLE_ENGINEER: 3,
        ROLE_OPERATOR: 2,
        ROLE_VIEWER: 1,
    }

    # ── Fields ──────────────────────────────────────────
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER)
    display_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    organization = models.CharField(max_length=200, blank=True)
    timezone = models.CharField(max_length=50, default='Asia/Ho_Chi_Minh')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'station'

    def __str__(self):
        return self.display_name or self.user.username

    # ── Role helpers ────────────────────────────────────
    @property
    def is_banned(self):
        return not self.user.is_active

    @property
    def role_level(self):
        return self.ROLE_HIERARCHY.get(self.role, 0)

    def has_role(self, required_role):
        """Kiểm tra user có role >= required_role không."""
        if self.is_banned:
            return False
        required_level = self.ROLE_HIERARCHY.get(required_role, 0)
        return self.role_level >= required_level

    @property
    def is_admin(self):
        return self.has_role(self.ROLE_ADMIN)

    @property
    def is_manager(self):
        return self.has_role(self.ROLE_MANAGER)

    @property
    def is_engineer(self):
        return self.has_role(self.ROLE_ENGINEER)

    @property
    def is_operator(self):
        return self.has_role(self.ROLE_OPERATOR)
