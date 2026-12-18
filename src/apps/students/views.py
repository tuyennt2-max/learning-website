from django.contrib import messages
from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.accounts.permissions import require_role
from apps.attendance.history import monthly_history, recent_months
from apps.classes.models import Classroom
from apps.enrollments.models import Enrollment
from .forms import ProfileForm
from .models import Student, StudentPrivate


@require_role("teacher")
@never_cache
@require_GET
def directory(request):
    rooms = Classroom.objects.filter(teacher=request.user, is_active=True).order_by("name")
    memberships = Enrollment.objects.filter(classroom__in=rooms, status="active")
    roster = Student.objects.filter(enrollment__in=memberships).distinct().select_related(
        "user"
    ).prefetch_related(Prefetch("enrollment_set", queryset=memberships.select_related("classroom").order_by("classroom__name", "pk"),
                               to_attr="memberships")).order_by("full_name", "pk")
    return render(request, "teacher/directory.html", {
        "title": "Quản lý học sinh", "roster": roster, "rooms": rooms,
    })


def active_member(actor, pk, student_id, lock=False):
    qs = Enrollment.objects.select_related("classroom", "student", "student__user")
    if lock:
        qs = qs.select_for_update()
    return get_object_or_404(qs, classroom_id=pk, classroom__teacher=actor,
                             classroom__is_active=True, student_id=student_id, status="active")


@require_role("teacher")
@never_cache
@require_http_methods(["GET", "POST"])
@transaction.atomic
def profile(request, pk, student_id):
    member = active_member(request.user, pk, student_id, request.method == "POST")
    student = member.student
    private = StudentPrivate.objects.filter(student=student).first()
    form = ProfileForm(request.POST if request.method == "POST" else None, instance=student,
                       initial={"parent_phone": private.parent_phone, "internal_notes": private.internal_notes}
                       if private else {})
    if form.is_valid():
        form.save()
        StudentPrivate.objects.update_or_create(student=student, defaults={
            key: form.cleaned_data[key] for key in ("parent_phone", "internal_notes")
        })
        messages.success(request, "Đã cập nhật hồ sơ học sinh.")
        return redirect("student_profile", pk=pk, student_id=student_id)
    history = monthly_history(Enrollment.objects.filter(pk=member.pk), request.GET.get("month"), recent_months())
    return render(request, "teacher/profile.html", {
        "study": history, "teacher": True,
        "title": "Hồ sơ học sinh", "form": form, "student": student, "room": member.classroom,
        "other_rooms": Classroom.objects.filter(
            teacher=request.user, is_active=True, enrollment__student=student,
            enrollment__status="active").exclude(pk=pk),
    })


@require_role("teacher")
@require_POST
@transaction.atomic
def remove(request, pk, student_id):
    member = active_member(request.user, pk, student_id, True)
    member.status = "removed"
    member.save(update_fields=["status"])
    messages.success(request, f"Đã cho {member.student.full_name} rời lớp. Có thể ghi danh lại bằng tài khoản cũ.")
    return redirect("class_members", pk=pk)
