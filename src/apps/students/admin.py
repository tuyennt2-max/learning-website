from django.contrib import admin
from core.admin import BrowseAdmin
from .models import Student, StudentPrivate


@admin.register(Student)
class StudentAdmin(BrowseAdmin):
    label = "Học sinh"
    list_display = ["id","full_name","user","school","school_class","phone"]
    search_fields = ["full_name","user__username","phone"]


@admin.register(StudentPrivate)
class StudentPrivateAdmin(BrowseAdmin):
    label = "Thông tin phụ huynh"
    list_display = ["id","student__full_name","parent_phone"]
    search_fields = ["student__full_name"]
    list_select_related = ["student"]

