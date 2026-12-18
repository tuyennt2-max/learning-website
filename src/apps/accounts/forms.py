import re
from unicodedata import normalize

from django import forms
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm, PasswordChangeForm
from django.core.validators import validate_email
from django.db import transaction

from apps.students.forms import StudentNameField
from apps.students.models import Student
from .models import User


def canonical_login(value):
    value = normalize("NFKC", value.strip())
    if "@" in value:
        return value.lower()
    digits = re.sub(r"[ .-]", "", value)
    if digits.startswith("+84"):
        digits = "0" + digits[3:]
    return digits if re.fullmatch(r"0[35789][0-9]{8}", digits) else value


class RegistrationForm(BaseUserCreationForm):
    full_name = StudentNameField(widget=forms.TextInput(attrs={"autocomplete": "name"}),
                                 error_messages={"duplicate_name": "Không thể đăng ký với họ tên này. Hãy liên hệ giáo viên."})
    username = forms.CharField(label="Email hoặc số điện thoại", max_length=150,
                               widget=forms.TextInput(attrs={"autocomplete": "username"}))
    field_order = ["full_name", "username", "password1", "password2"]

    class Meta:
        model = User
        fields = ("username",)

    def clean_username(self):
        value = canonical_login(self.cleaned_data["username"])
        if "@" in value:
            validate_email(value)
            self.instance.email = value
        elif not re.fullmatch(r"0[35789][0-9]{8}", value):
            raise forms.ValidationError("Nhập email hoặc số di động Việt Nam hợp lệ.")
        if User.objects.filter(username__iexact=value).exists():
            raise forms.ValidationError("Tài khoản đã tồn tại.")
        return value

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Student.objects.create(user=user, full_name=self.cleaned_data["full_name"],
                                   phone="" if user.email else user.username)
        return user


class LoginForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Thông tin đăng nhập không đúng hoặc tài khoản đang tạm khóa.",
    }

    def clean_username(self):
        raw = self.cleaned_data["username"]
        value = canonical_login(raw)
        if raw != value and User.objects.filter(username=raw).exists():
            return raw
        return value


class AccountPasswordForm(PasswordChangeForm):
    def clean_new_password1(self):
        password = self.cleaned_data["new_password1"]
        if password == self.cleaned_data.get("old_password"):
            raise forms.ValidationError("Mật khẩu mới phải khác mật khẩu hiện tại.")
        return password
