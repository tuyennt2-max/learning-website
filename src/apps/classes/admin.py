from django.contrib import admin
from core.admin import BrowseAdmin
from .models import Classroom, InviteCode


@admin.register(Classroom)
class ClassroomAdmin(BrowseAdmin):
    label = "Lớp và lịch học"
    list_display = ["id","name","teacher","mode","timetable","tuition","is_active"]
    search_fields = ["name","teacher__username"]
    list_filter = ["mode","is_active"]

    @admin.display(description="Lịch học")
    def timetable(self, obj):
        times = []
        for slot in obj.slots:
            day = str(slot["day"])
            if day in list("0123456"):
                day = "CN" if day == "6" else f"Thứ {int(day)+2}"
            times.append(f"{day} {slot['time']}" + (f"–{slot['end']}" if slot.get("end") else ""))
        return ", ".join(times) or obj.schedule


@admin.register(InviteCode)
class InviteCodeAdmin(BrowseAdmin):
    label = "Mã tham gia"
    list_display = ["id","classroom__name","uses","expires_at","enabled"]
    search_fields = ["classroom__name"]
    list_filter = ["enabled"]
    list_select_related = ["classroom"]

