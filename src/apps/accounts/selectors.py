from django.db.models import Count, Q
from django.utils import timezone

from apps.attendance.history import monthly_history, recent_months
from apps.classes.models import Classroom
from apps.enrollments.models import Enrollment
from apps.feedback.models import Feedback
from apps.grades.models import Grade
from apps.classes.calendar import calendar_week


def dashboard(user, *, teacher, offset=0, month=None):
    today = timezone.localdate()
    try:
        offset = max(-520, min(520, int(offset)))
    except (TypeError, ValueError):
        offset = 0
    rooms = Classroom.objects.filter(is_active=True)
    members = Enrollment.objects.filter(status="active", classroom__is_active=True)
    if teacher:
        rooms = rooms.filter(teacher=user)
        members = members.filter(classroom__teacher=user)
        name = user.get_full_name() or user.username
    else:
        members = members.filter(student=user.student)
        rooms = rooms.filter(pk__in=members.values("classroom_id"))
        name = user.student.full_name

    months = recent_months()
    bounds = {"session__starts_at__gte": min(months.values()), "session__starts_at__lte": timezone.now()}
    grades = Grade.objects.filter(enrollment__in=members, **bounds)
    feedback = Feedback.objects.filter(
        Q(enrollment__in=members) | Q(enrollment=None, session__classroom__in=rooms), **bounds
    )
    if teacher:
        rooms = rooms.annotate(size=Count("enrollment", filter=Q(enrollment__status="active")))
    classes = list(rooms.order_by("name", "pk"))
    return {
        "teacher": teacher, "name": name, "initial": name[0].upper(),
        "archived": Classroom.objects.filter(teacher=user, is_active=False).order_by("name") if teacher else [],
        "today": today, "classes": classes, 
        **calendar_week(classes, today, offset),
        "online": sum(room.mode == "online" for room in classes),
        "people": members.values("student_id").distinct().count() if teacher else None,
        "grade_count": grades.count() if not teacher else None,
        "study": None if teacher else monthly_history(members, month, months),
        "grades": grades.select_related("session__classroom", "enrollment__student").order_by("-created_at", "-pk")[:5],
        "feedback": feedback.select_related("session__classroom", "enrollment__student").order_by("-created_at", "-pk")[:5],
    }
