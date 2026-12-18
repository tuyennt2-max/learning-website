from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class AccountAdmin(UserAdmin):
    list_display = (*UserAdmin.list_display, "password_status")

    @admin.display(description="Mật khẩu")
    def password_status(self, obj):
        if obj.password and obj.has_usable_password():
            return "Đã đặt"
        return "Chưa đặt hoặc đã vô hiệu hóa"
