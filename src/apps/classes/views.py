from apps.students.models import Student
from django.contrib import messages
from django.db import transaction
from django.views.decorators.debug import sensitive_post_parameters
from django.db import IntegrityError
from django.views.decorators.cache import never_cache
from apps.students.forms import DUPLICATE_NAME, NewStudentForm
from apps.students.services import create_student
from apps.enrollments.models import Enrollment
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST

from apps.accounts.permissions import require_role
from .forms import ClassroomForm, EnrollForm, Schedule
from .models import Classroom


def class_list():
    return redirect(reverse("teacher") + "#classes")


@require_role("teacher")
@require_http_methods(["GET", "POST"])
def classroom_form(request, pk=None):
    room = (get_object_or_404(Classroom, pk=pk, teacher=request.user, is_active=True)
            if pk is not None else Classroom(teacher=request.user))
    form = ClassroomForm(request.POST if request.method == "POST" else None, instance=room)
    initial = [
        slot if len(slot["day"]) == 1 else dict(slot, day="date", date=slot["day"])
        for slot in room.slots
    ]
    posted = request.method == "POST"
    schedule = Schedule(request.POST if posted else None, initial=initial, prefix="slots")
    if posted and form.is_valid() and schedule.is_valid():
        saved = form.save(commit=False)
        if schedule.slots or room.slots:
            schedule.apply(saved)
        saved.save()
        messages.success(request, f"Đã lưu lớp {saved.name}.")
        return class_list()
    return render(request, "teacher/classroom.html", {
        "form": form, "schedule": schedule, "title": "Sửa lớp" if pk else "Thêm lớp",
    })


@require_role("teacher")
@require_POST
def change_archive(request, pk, archive):
    room = get_object_or_404(Classroom, pk=pk, teacher=request.user, is_active=archive)
    room.is_active = not archive
    room.save(update_fields=["is_active"])
    return class_list()


@require_role("teacher")
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
@transaction.atomic
def members(request, pk, new=False):
    rooms = Classroom.objects.select_for_update() if request.method == "POST" else Classroom.objects
    room = get_object_or_404(rooms, pk=pk, teacher=request.user, is_active=True)
    if request.method == "GET" and not new and request.GET.get("add") != "1":
        roster = Student.objects.filter(
            enrollment__classroom=room, enrollment__status="active",
        ).select_related("user").order_by("full_name", "pk")
        return render(request, "teacher/roster.html", {
            "title": room.name, "room": room, "roster": roster,
        })
    data = request.POST if request.method == "POST" else None
    form = NewStudentForm(data) if new else EnrollForm(data, room=room)
    if data is not None and form.is_valid():
        if new:
            name = form.cleaned_data["full_name"]
            try:
                student, password = create_student(name)
            except IntegrityError:
                if not Student.objects.filter(full_name__iexact=name).exists():
                    raise
                form.add_error("full_name", DUPLICATE_NAME)
                return render(request, "teacher/classroom.html", {
                    "form": form, "title": room.name, "room": room, "new": True,
                })
        else:
            student = form.cleaned_data["student"]
        Enrollment.objects.update_or_create(
            student=student, classroom=room, defaults={"status": "active"},
        )
        if new:
            return render(request, "teacher/credentials.html", {
                "title": "Tạo học sinh thành công", "room": room, "student": student,
                "initial_password": password,
            })
        messages.success(request, f"Đã thêm {student.full_name} vào lớp {room.name}.")
        return redirect("class_members", pk=pk)
    return render(request, "teacher/classroom.html", {
        "form": form, "title": room.name, "room": room, "new": new,
    })
