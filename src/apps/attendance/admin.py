from django.contrib import admin
from core.admin import BrowseAdmin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(BrowseAdmin):
    label = "Điểm danh"
    list_display = ["id","enrollment__student__full_name","session__classroom__name","session__starts_at","status"]
    search_fields = ["enrollment__student__full_name","session__classroom__name"]
    list_filter = ["status"]
    list_select_related = ["enrollment__student","session__classroom","session"]

