from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from station.models.profile import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    fields = ('role', 'display_name', 'phone', 'organization', 'timezone')


class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]
    list_display = ('username', 'email', 'get_role', 'get_organization', 'is_active')
    list_filter = BaseUserAdmin.list_filter + ('profile__role',)

    @admin.display(description='Role', ordering='profile__role')
    def get_role(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.get_role_display()
        return '-'

    @admin.display(description='Đơn vị')
    def get_organization(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.organization
        return '-'


admin.site.unregister(User)
admin.site.register(User, UserAdmin)
