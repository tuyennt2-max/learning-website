from datetime import datetime
from django.contrib import messages
from django.db import transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.accounts.permissions import require_role
from apps.classes.calendar import calendar_week
from apps.classes.models import Classroom
from apps.enrollments.models import Enrollment
from apps.sessions.models import LessonSession
from .forms import LessonPicker
from .history import recent_months
from .services import lesson_rows, save_lesson


@require_role("teacher")
@never_cache
@require_http_methods(["GET", "POST"])
@transaction.atomic
def roll_call(request, pk, lesson_id=None):
    posted = request.method == "POST"
    rooms = Classroom.objects.select_for_update() if posted else Classroom.objects
    room = get_object_or_404(rooms, pk=pk, teacher=request.user, is_active=True)
    earliest = min(recent_months().values())
    lessons = LessonSession.objects.filter(classroom=room, starts_at__gte=earliest)
    now = timezone.localtime()
    planned = calendar_week([room], now.date(), 0)["sessions"]
    default = min((timezone.localtime(s.starts_at) for s in planned),
                  key=lambda t: abs((t - now).total_seconds()), default=now.replace(second=0, microsecond=0))
    lesson = get_object_or_404(lessons, pk=lesson_id) if lesson_id else None
    start = timezone.localtime(lesson.starts_at) if lesson else default
    picker = LessonPicker(request.GET if request.GET and not lesson else None,
                          initial={"day": start.date(), "start": start.time()})
    if picker.is_bound:
        if picker.is_valid():
            start = timezone.make_aware(datetime.combine(picker.cleaned_data["day"], picker.cleaned_data["start"]))
        else:
            start = None
    if start and start < earliest:
        picker.add_error("day", "Chỉ tra cứu được tháng hiện tại và 5 tháng trước.")
        start = None
    if start and not lesson:
        lesson = lessons.filter(starts_at=start).first()
    members = list(Enrollment.objects.filter(classroom=room, status="active").select_related(
        "student").order_by("student__full_name", "pk"))
    rows, version = lesson_rows(lesson, members, request.POST if posted else None, start) if start else ([], "")
    error = ""
    if posted:
        if not rows or request.POST.get("version") != version:
            error = "Buổi học hoặc danh sách lớp đã thay đổi. Đã tải lại dữ liệu mới nhất, vui lòng kiểm tra trước khi sửa."
            if start:
                rows, version = lesson_rows(lesson, members, None, start)
        elif not all([form.is_valid() for _, form in rows]):
            error = "Kiểm tra lại các dòng được đánh dấu. Chưa lưu thay đổi."
        elif any(field.html_name not in request.POST for _, form in rows for field in form):
            error = "Dữ liệu gửi lên chưa đầy đủ. Vui lòng tải lại trang."
        elif not any(form.has_changed() for _, form in rows):
            error = "Chưa có thay đổi để lưu."
        else:
            saved = save_lesson(request.user, room, start, rows)
            messages.success(request, "Đã lưu sổ buổi học.")
            return redirect("lesson_book", pk=pk, lesson_id=saved.pk)
    return render(request, "teacher/attendance.html", {
        "title": "Điểm danh", "room": room, "picker": picker, "rows": rows, "start": start,
        "lesson": lesson, "version": version, "error": error, "planned": planned,
        "history": lessons.filter(starts_at__lte=now).annotate(total=Count("attendance")).order_by("-starts_at"),
    })
