from django.contrib import admin
from core.admin import BrowseAdmin
from .models import Enrollment


@admin.register(Enrollment)
class EnrollmentAdmin(BrowseAdmin):
    label = "Thành viên lớp"
    list_display = ["id","student__full_name","student__user__username","classroom__name","status","joined_at"]
    search_fields = ["student__full_name","student__user__username","classroom__name"]
    list_filter = ["status","classroom__name"]
    list_select_related = ["student","student__user","classroom"]

