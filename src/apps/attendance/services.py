from hashlib import sha256
import json

from apps.audit_logs.services import audited_change
from apps.feedback.models import Feedback
from apps.grades.models import Grade
from apps.sessions.models import LessonSession
from .forms import LessonRow
from .models import Attendance


CATEGORY = "Điểm buổi học"


def lesson_rows(lesson, members, data, start):
    values = {m.pk: {"status": "", "score": None, "feedback": ""} for m in members}
    if lesson:
        for record in Attendance.objects.filter(session=lesson, enrollment_id__in=values):
            values[record.enrollment_id]["status"] = record.status
        for record in Grade.objects.filter(session=lesson, enrollment_id__in=values, category=CATEGORY):
            values[record.enrollment_id]["score"] = record.score
        for record in Feedback.objects.filter(session=lesson, enrollment_id__in=values):
            values[record.enrollment_id]["feedback"] = record.body
    version = sha256(json.dumps([start.isoformat(), values], default=str, sort_keys=True).encode()).hexdigest()
    rows = [(m, LessonRow(data, prefix=str(m.pk), initial=values[m.pk])) for m in members]
    return rows, version


def save_lesson(actor, room, start, rows):
    with audited_change(actor):
        lesson, _ = LessonSession.objects.get_or_create(classroom=room, starts_at=start)
        for member, form in rows:
            target = {"session": lesson, "enrollment": member}
            for key, model, field in (("status", Attendance, "status"), ("score", Grade, "score"),
                                      ("feedback", Feedback, "body")):
                if key not in form.changed_data:
                    continue
                value = form.cleaned_data[key]
                lookup = dict(target)
                if model is Grade:
                    lookup["category"] = CATEGORY
                if value in ("", None):
                    model.objects.filter(**lookup).delete()
                else:
                    fields = {field: value}
                    create = {**fields, "source": room.mode} if model is Grade else fields
                    model.objects.update_or_create(**lookup, defaults=fields, create_defaults=create)
    return lesson
