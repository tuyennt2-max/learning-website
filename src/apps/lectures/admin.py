from django.contrib import admin
from core.admin import BrowseAdmin
from .models import Lecture, Attachment, WatchProgress


@admin.register(Lecture)
class LectureAdmin(BrowseAdmin):
    label = "Bài giảng"
    list_display = ["id","title","session__classroom__name","published","opens_at"]
    search_fields = ["title","session__classroom__name"]
    list_filter = ["published"]
    list_select_related = ["session__classroom"]


@admin.register(Attachment)
class AttachmentAdmin(BrowseAdmin):
    label = "Tài liệu"
    list_display = ["id","name","lecture__title"]
    search_fields = ["name","lecture__title"]
    list_select_related = ["lecture"]


@admin.register(WatchProgress)
class WatchProgressAdmin(BrowseAdmin):
    label = "Tiến độ xem bài"
    list_display = ["id","enrollment__student__full_name","lecture__title","percent","updated_at"]
    search_fields = ["enrollment__student__full_name","lecture__title"]
    list_select_related = ["enrollment__student","lecture"]

