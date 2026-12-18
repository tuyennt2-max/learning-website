from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from apps.attendance.models import Attendance
from apps.audit_logs.models import AuditLog
from apps.audit_logs.services import audited_change
from apps.classes.models import Classroom
from apps.enrollments.models import Enrollment
from apps.feedback.models import Feedback
from apps.payments.models import Payment, TuitionPeriod
from apps.payments.selectors import has_paid_access
from apps.sessions.models import LessonSession
from apps.students.models import Student


class ClassroomTests(TestCase):
    def setUp(self):
        self.teacher = get_user_model().objects.create_user("teacher")
        student = Student.objects.create(user=get_user_model().objects.create_user("pupil"), full_name="An")
        for mode in ("online", "offline"):
            room = Classroom.objects.create(teacher=self.teacher, name=mode, mode=mode, tuition=500000)
            setattr(self, mode, Enrollment.objects.create(student=student, classroom=room, status="active"))
        self.session = LessonSession.objects.create(classroom=self.offline.classroom, starts_at=timezone.now())

    def test_attendance_and_history(self):
        with audited_change(self.teacher):
            row = Attendance.objects.create(session=self.session, enrollment=self.offline, status="present")
            Attendance.objects.filter(pk=row.pk).update(status="late")
        change = AuditLog.objects.get(action="UPDATE", table_name="attendance_attendance")
        self.assertEqual(change.actor, self.teacher)
        self.assertEqual(change.before["status"], "present")
        self.assertEqual(change.after["status"], "late")
        for enrollment in (self.offline, self.online):
            with self.assertRaises(IntegrityError), transaction.atomic():
                Attendance.objects.create(session=self.session, enrollment=enrollment, status="late")

    def test_general_and_private_feedback(self):
        Feedback.objects.create(session=self.session, body="Ôn tập")
        Feedback.objects.create(session=self.session, enrollment=self.offline, body="Tốt")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Feedback.objects.create(session=self.session, body="Trùng")

    def test_paid_period(self):
        day = timezone.localdate()
        period = TuitionPeriod.objects.create(enrollment=self.online, starts_on=day,
            ends_on=day, due_on=day, amount=500000)
        self.assertFalse(has_paid_access(self.online))
        data = dict(period=period, amount=500000, method="cash", status="confirmed",
                    confirmed_by=self.teacher, confirmed_at=timezone.now())
        Payment.objects.create(**data)
        self.assertTrue(has_paid_access(self.online))
        self.assertFalse(has_paid_access(self.offline))
        self.assertFalse(has_paid_access(self.online, day + timedelta(days=1)))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Payment.objects.create(**data)
