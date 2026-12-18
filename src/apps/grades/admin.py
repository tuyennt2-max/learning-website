from django.contrib import admin
from core.admin import BrowseAdmin
from .models import Grade


@admin.register(Grade)
class GradeAdmin(BrowseAdmin):
    label = "Điểm số"
    list_display = ["id","enrollment__student__full_name","session__classroom__name","session__starts_at","category","score","weight"]
    search_fields = ["enrollment__student__full_name","session__classroom__name"]
    list_filter = ["source"]
    list_select_related = ["enrollment__student","session__classroom","session"]

