from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Profile, Station


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Tên đăng nhập",
                "autofocus": True,
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Mật khẩu",
            }
        )
    )

    error_messages = {
        "invalid_login": "Tên đăng nhập hoặc mật khẩu không đúng.",
        "inactive": "Tài khoản này đang bị khóa.",
    }


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["display_name", "phone", "organization", "timezone"]
        widgets = {
            "display_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Tên hiển thị"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Số điện thoại"}),
            "organization": forms.TextInput(attrs={"class": "form-control", "placeholder": "Đơn vị vận hành"}),
            "timezone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Asia/Ho_Chi_Minh"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)


class StationForm(forms.ModelForm):
    class Meta:
        model = Station
        fields = [
            "province_code",
            "plant_code",
            "name",
            "longitude",
            "latitude",
            "station_status",
            "is_active",
            "debug_mode",
        ]
        widgets = {
            "province_code": forms.Select(attrs={"class": "form-control"}),
            "plant_code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ví dụ: NL3-H1"}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Tên trạm"}),
            "longitude": forms.NumberInput(attrs={"class": "form-control", "step": "any", "placeholder": "103.123456"}),
            "latitude": forms.NumberInput(attrs={"class": "form-control", "step": "any", "placeholder": "22.123456"}),
            "station_status": forms.Select(attrs={"class": "form-control"}),
        }
