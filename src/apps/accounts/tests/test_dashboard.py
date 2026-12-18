from django.test import TestCase
from django.utils import timezone

from apps.classes.models import Classroom
from apps.enrollments.models import Enrollment
from apps.feedback.models import Feedback
from apps.grades.models import Grade
from apps.sessions.models import LessonSession
from apps.students.models import Student
from ..models import User


class DashboardTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_superuser("teacher")
        room = Classroom.objects.create(name="Toán 9", mode="online", tuition=100, teacher=self.teacher)
        lesson = LessonSession.objects.create(classroom=room, starts_at=timezone.now())
        Feedback.objects.create(session=lesson, body="Nhận xét chung")
        for name in ["An", "Bình"]:
            user = User.objects.create_user(name)
            student = Student.objects.create(user=user, full_name=name)
            member = Enrollment.objects.create(classroom=room, student=student, status="active")
            Feedback.objects.create(session=lesson, enrollment=member, body="Riêng " + name)
            Grade.objects.create(session=lesson, enrollment=member, category="Điểm " + name,
                                 score=8, source="online")
        self.user = user
        self.member = member

    def test_private_results(self):
        self.client.force_login(self.user)
        response = self.client.get("/student/")
        for text in ["Toán 9", "Nhận xét chung", "Riêng Bình", "Điểm Bình"]:
            self.assertContains(response, text)
        for text in ["Riêng An", "Điểm An", "Vào trang quản trị"]:
            self.assertNotContains(response, text)
        self.member.status = "removed"
        self.member.save()
        response = self.client.get("/student/")
        self.assertNotContains(response, "Toán 9")
        self.assertNotContains(response, "Nhận xét chung")

    def test_teacher_scope(self):
        other = User.objects.create_superuser("other")
        Classroom.objects.create(name="Lớp khác", mode="offline", tuition=50, teacher=other)
        self.client.force_login(self.teacher)
        response = self.client.get("/teacher/")
        self.assertNotContains(response, "Lớp khác")
        self.assertEqual(response.context["people"], 2)
        self.assertContains(response, "Riêng An")
        self.assertContains(response, "Vào trang quản trị")

    def test_management_links_are_teacher_only(self):
        for user, path, visible in [
            (self.teacher, "/teacher/", True),
            (self.user, "/student/", False),
        ]:
            self.client.force_login(user)
            response = self.client.get(path)
            check = self.assertContains if visible else self.assertNotContains
            check(response, "/admin/accounts/user/")
            check(response, "/teacher/password/")
