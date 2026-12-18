from collections import Counter
from datetime import datetime, timedelta

from django.db.models import Q
from django.utils import timezone

from apps.feedback.models import Feedback
from apps.grades.models import Grade
from .models import Attendance


def recent_months():
    """First instant of each of the six local calendar months, newest first."""
    current = timezone.localdate().replace(day=1)
    months = {}
    for _ in range(6):
        months[current.isoformat()[:7]] = timezone.make_aware(datetime.combine(current, datetime.min.time()))
        current = (current - timedelta(days=1)).replace(day=1)
    return months


def monthly_history(members, selected, months):
    keys = list(months)
    key = selected if selected in months else keys[0]
    index = keys.index(key)
    bounds = {"session__starts_at__gte": months[key]}
    if index:
        bounds["session__starts_at__lt"] = months[keys[index - 1]]
    else:
        bounds["session__starts_at__lte"] = timezone.now()

    events = {}
    counts = Counter()

    def event(record):
        return events.setdefault(record.session_id, {
            "lesson": record.session, "grades": [], "comments": [],
        })

    for mark in Attendance.objects.filter(enrollment__in=members, **bounds).select_related("session__classroom"):
        event(mark)["attendance"] = mark
        counts[mark.status] += 1
    for grade in Grade.objects.filter(enrollment__in=members, **bounds).select_related("session__classroom"):
        event(grade)["grades"].append(grade)
    scope = Q(enrollment__in=members) | Q(enrollment__isnull=True,
                                           session__classroom_id__in=members.values("classroom_id"))
    for note in Feedback.objects.filter(scope, **bounds).select_related("session__classroom"):
        event(note)["comments"].append(note)
    return {
        "months": months, "selected": key, "month": months[key],
        "invalid": selected is not None and selected not in months,
        "rows": sorted(events.values(), key=lambda r: r["lesson"].starts_at, reverse=True),
        "counts": [(label, counts[status]) for status, label in Attendance._meta.get_field("status").choices],
    }
