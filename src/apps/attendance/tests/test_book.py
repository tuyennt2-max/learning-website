from datetime import date, timedelta
from unittest.mock import patch

from django.utils import timezone
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.audit_logs.models import AuditLog
from apps.classes.models import Classroom
from apps.enrollments.models import Enrollment
from apps.feedback.models import Feedback
from apps.grades.models import Grade
from apps.sessions.models import LessonSession
from apps.students.models import Student, StudentPrivate
from ..history import recent_months
from ..models import Attendance


class BookTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_superuser("teacher")
        self.room = Classroom.objects.create(teacher=self.owner, name="Toán 6", mode="offline",
                                             tuition=100, slots=[{"day":"1","time":"17:00","end":"18:00"}])
        self.people = []
        for name in ("An", "Bình"):
            user = User.objects.create_user(name)
            student = Student.objects.create(full_name=name, user=user)
            self.people.append(Enrollment.objects.create(student=student, classroom=self.room, status="active"))
        self.first, self.second = self.people
        self.client.force_login(self.owner)
        self.url = reverse("roll_call", args=[self.room.pk]) + f"?day={timezone.localdate()}&start=00:00"
        self.profile = reverse("student_profile", args=[self.room.pk, self.first.student_id])
        self.remove = reverse("student_remove", args=[self.room.pk, self.first.student_id])

    def payload(self, url):
        result = self.client.get(url)
        data = {"version": result.context["version"]}
        for m in self.people:
            data[f"{m.pk}-status"] = "present" if m == self.first else "late"
            data[f"{m.pk}-score"] = "0" if m == self.first else "9.5"
            data[f"{m.pk}-feedback"] = "Riêng " + m.student.full_name
        return data

    def test_edit_and_privacy(self):
        data = self.payload(self.url)
        result = self.client.post(self.url, data)
        self.assertEqual(result.status_code, 302)
        self.assertEqual(LessonSession.objects.count(), 1)
        self.assertEqual(Attendance.objects.count(), 2)
        self.assertEqual(Grade.objects.get(enrollment=self.first).score, 0)
        self.assertEqual(Feedback.objects.count(), 2)
        self.assertEqual(AuditLog.objects.filter(actor=self.owner, table_name="attendance_attendance").count(), 2)
        self.assertContains(self.client.post(self.url, data), "đã thay đổi")
        changed = self.payload(result.url)
        changed[f"{self.first.pk}-status"] = "excused"
        changed[f"{self.first.pk}-score"] = "8.5"
        self.assertRedirects(self.client.post(result.url, changed), result.url)
        self.assertEqual(Grade.objects.count(), 2)
        self.assertEqual(Attendance.objects.count(), 2)
        self.assertEqual(Attendance.objects.get(enrollment=self.first).status, "excused")
        self.assertContains(self.client.get(self.profile), "Vắng có phép")
        self.client.force_login(self.first.student.user)
        page = self.client.get("/student/")
        self.assertContains(page, "Riêng An")
        self.assertNotContains(page, "Riêng Bình")
        self.assertContains(page, "Vắng có phép")
        self.assertContains(page, 'data-state="excused"')
        self.assertNotContains(page, 'data-state="late"')

    def test_invalid_does_not_partially_save(self):
        data = self.payload(self.url)
        for key, value in (("score", "11"), ("status", "unknown")):
            response = self.client.post(self.url, {**data, f"{self.second.pk}-{key}":value})
            self.assertContains(response, "Chưa lưu")
        self.assertFalse(Attendance.objects.exists())
        self.assertFalse(LessonSession.objects.exists())

    def test_profiles(self):
        self.assertContains(self.client.get(reverse("student_directory")),
                            f'<a class="student-name" href="{self.profile}">An</a>', html=True)
        data = dict(full_name="An", parent_phone="0901234567", school="Trường A",
                    phone="0912345678", internal_notes="Chỉ giáo viên xem")
        self.assertRedirects(self.client.post(self.profile, data), self.profile)
        self.assertEqual(StudentPrivate.objects.get().parent_phone, data["parent_phone"])
        self.assertContains(self.client.get(self.profile), data["internal_notes"])
        self.assertContains(self.client.post(self.profile, {**data, "full_name":"Bình"}), "đã tồn tại")
        self.client.force_login(self.first.student.user)
        page = self.client.get("/student/")
        self.assertNotContains(page, data["parent_phone"])
        self.assertNotContains(page, data["internal_notes"])
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(self.remove).status_code, 405)
        self.assertEqual(self.client.post(self.remove).status_code, 302)
        self.assertEqual(self.client.get(self.profile).status_code, 404)
        self.assertEqual(Student.objects.count(), 2)
        self.assertEqual(self.room.enrollment_set.filter(status="active").count(), 1)

    def test_scope(self):
        for user, code in [(User.objects.create_superuser("other"),404),(self.first.student.user,403)]:
            self.client.force_login(user)
            for path in (self.url, self.profile, self.remove):
                self.assertEqual(self.client.post(path).status_code, code)
        self.assertEqual(self.client.get(reverse("student_directory")).status_code, 403)
        self.assertFalse(Attendance.objects.exists())

    def test_year_boundary(self):
        with patch("apps.attendance.history.timezone.localdate", return_value=date(2027, 2, 1)):
            self.assertEqual(list(recent_months()), [
                "2027-02", "2027-01", "2026-12", "2026-11", "2026-10", "2026-09"])

    def test_month_boundaries_and_storage(self):
        months = recent_months()
        key = min(months)
        cutoff = months[key]
        old = cutoff - timedelta(minutes=1)
        for stamp, title in [(old, "Ngoài phạm vi"), (cutoff, "Đầu tháng")]:
            lesson = LessonSession.objects.create(classroom=self.room, starts_at=stamp)
            Grade.objects.create(session=lesson, enrollment=self.first, score=8, category=title, source="offline")
            if stamp == old:
                old_url = reverse("lesson_book", args=[self.room.pk, lesson.pk])
        Feedback.objects.create(session=lesson, body="Ghi chú chung")
        self.assertEqual(self.client.get(old_url).status_code, 404)
        picker = self.client.get(reverse("roll_call", args=[self.room.pk]), {"day": old.date(), "start": "23:59"})
        self.assertIsNone(picker.context["start"])
        for user, path in [(self.owner, self.profile), (self.first.student.user, "/student/")]:
            self.client.force_login(user)
            page = self.client.get(path, {"month": key})
            self.assertContains(page, "Đầu tháng")
            self.assertContains(page, "Ghi chú chung")
            self.assertNotContains(page, "Ngoài phạm vi")
            page = self.client.get(path, {"month": old.strftime("%Y-%m")})
            self.assertTrue(page.context["study"]["invalid"])
            self.assertEqual(page.context["study"]["rows"], [])
            self.assertNotContains(page, "Ngoài phạm vi")
        self.assertEqual(Grade.objects.count(), 2)
