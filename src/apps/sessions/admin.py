from django.contrib import admin
from core.admin import BrowseAdmin
from .models import LessonSession


@admin.register(LessonSession)
class LessonSessionAdmin(BrowseAdmin):
    label = "Buổi học"
    list_display = ["id","classroom__name","starts_at","content"]
    search_fields = ["classroom__name","content"]
    list_filter = ["starts_at"]
    list_select_related = ["classroom"]

