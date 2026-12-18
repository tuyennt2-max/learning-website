from django.contrib import admin
from core.admin import BrowseAdmin
from .models import Feedback


@admin.register(Feedback)
class FeedbackAdmin(BrowseAdmin):
    label = "Nhận xét"
    list_display = ["id","session__classroom__name","enrollment__student__full_name","body","created_at"]
    search_fields = ["enrollment__student__full_name","body"]
    list_select_related = ["session__classroom","enrollment__student"]

