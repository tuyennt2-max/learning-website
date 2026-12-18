from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.students.models import Student
from ..models import Classroom


class ClassroomTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_superuser("teacher")
        self.other = User.objects.create_superuser("other")
        self.client.force_login(self.owner)
        self.data = dict(name="Toán 9A", mode="online", tuition=100000,
                         teacher=self.other.pk, **{"slots-TOTAL_FORMS": 0, "slots-INITIAL_FORMS": 0})

    def test_class_lifecycle(self):
        self.assertContains(self.client.get(reverse("class_create")), "Lưu lớp")
        self.assertEqual(self.client.post(reverse("class_create"), self.data).status_code, 302)
        room = Classroom.objects.get()
        self.assertEqual(room.teacher, self.owner)
        self.assertContains(self.client.get(reverse("teacher")), room.name)
        self.client.post(reverse("class_edit", args=[room.pk]), {**self.data, "name": "Toán 9B"})
        room.refresh_from_db()
        self.assertEqual(room.name, "Toán 9B")
        archive = reverse("class_archive", args=[room.pk])
        self.assertEqual(self.client.get(archive).status_code, 405)
        self.client.post(archive)
        page = self.client.get(reverse("teacher"))
        self.assertFalse(page.context["classes"])
        self.assertContains(page, "Khôi phục")
        self.client.post(reverse("class_restore", args=[room.pk]))
        room.refresh_from_db()
        self.assertTrue(room.is_active)

    def test_permissions_and_validation(self):
        self.client.post(reverse("class_create"), {**self.data, "tuition": -1})
        self.assertFalse(Classroom.objects.exists())
        room = Classroom.objects.create(teacher=self.other, name="Khác", tuition=10, mode="online")
        for route in ("class_edit", "class_archive"):
            self.assertEqual(self.client.post(reverse(route, args=[room.pk]), self.data).status_code, 404)
        student = User.objects.create_user("student")
        Student.objects.create(user=student, full_name="An")
        self.client.force_login(student)
        self.assertEqual(self.client.post(reverse("class_create"), self.data).status_code, 403)
        self.assertNotContains(self.client.get(reverse("student")), "Thêm lớp")

    def test_enrollment(self):
        room = Classroom.objects.create(teacher=self.owner, name="Toán", tuition=0, mode="online")
        url = reverse("class_members", args=[room.pk])
        new = reverse("class_new_student", args=[room.pk])
        user = User.objects.create_user("student")
        student = Student.objects.create(user=user, full_name="An")
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(url, {"student": student.pk}).status_code, 404)
        self.client.force_login(self.owner)
        self.assertRedirects(self.client.post(url, {"student": student.pk}), url)
        self.client.post(url, {"student": student.pk})
        self.assertEqual(room.enrollment_set.count(), 1)
        created = self.client.post(new, {"full_name": "Nguyễn Bình"})
        self.assertContains(created, "Tạo học sinh thành công")
        self.assertEqual(room.enrollment_set.filter(status="active").count(), 2)
        self.assertContains(self.client.get(url), "Bình")
        self.client.force_login(user)
        self.assertContains(self.client.get(reverse("student")), room.name)
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_live_teacher_flow(self):
        self.client.logout()
        page = self.client.get("/")
        self.assertNotContains(page, "Demo")
        self.assertNotContains(page, "/demo/")
        for url in ("/demo/", "/demo/teacher/"):
            response = self.client.get(url, follow=True)
            self.assertEqual(response.resolver_match.url_name, "login")

        self.owner.set_password("Test-Flow-786!")
        self.owner.save()
        page = self.client.post("/login/", {
            "username": self.owner.username, "password": "Test-Flow-786!",
        }, follow=True)
        self.assertEqual(page.resolver_match.url_name, "teacher")
        self.assertContains(page, reverse("class_create"))
        created = self.client.post(reverse("class_create"), self.data, follow=True)
        self.assertContains(created, "Đã lưu lớp Toán 9A.")
        room = Classroom.objects.get(teacher=self.owner)
        url = reverse("class_members", args=[room.pk])
        student = Student.objects.create(user=User.objects.create_user("lan"), full_name="Lan")
        saved = self.client.post(url, {"student": student.pk}, follow=True)
        self.assertContains(saved, "Đã thêm Lan vào lớp Toán 9A.")
        self.assertContains(self.client.get(url), "Danh sách lớp (1)")
        self.assertContains(self.client.get("/teacher/"), "1 học sinh")
        self.assertTrue(room.enrollment_set.filter(student=student, status="active").exists())

    def test_calendar(self):
        from django.utils import timezone
        from apps.sessions.models import LessonSession

        today = timezone.localdate()
        data = {**self.data, "slots-TOTAL_FORMS": 3,
                "slots-0-day": "1", "slots-0-time": "16:30", "slots-0-end": "18:00",
                "slots-1-day": "5", "slots-1-time": "08:00", "slots-1-end": "09:30",
                "slots-2-day": "date", "slots-2-date": today.isoformat(), "slots-2-time": "09:45", "slots-2-end": "10:45"}
        self.assertEqual(self.client.post(reverse("class_create"), data).status_code, 302)
        room = Classroom.objects.get()
        self.assertEqual(len(room.slots), 3)
        page = self.client.get("/teacher/")
        self.assertEqual(len(page.context["sessions"]), 3)
        self.assertContains(page, '<time>16:30–18:00</time>')
        self.assertContains(page, '<time>09:45–10:45</time>')
        self.assertContains(page, 'class="day-title"', count=7)
        self.assertEqual(room.slots[0]["end"], "18:00")
        self.assertContains(page, '08:00')
        LessonSession.objects.create(classroom=room, starts_at=page.context["sessions"][0].starts_at)
        self.assertEqual(len(self.client.get("/teacher/").context["sessions"]), 3)
        self.assertEqual(len(self.client.get("/teacher/?week=1").context["sessions"]), 2)
        url = reverse("class_edit", args=[room.pk])
        self.assertContains(self.client.get(url), "slots-0-day")
        changed = {**data, "slots-INITIAL_FORMS": 3, "slots-1-DELETE": "on"}
        self.assertEqual(self.client.post(url, changed).status_code, 302)
        room.refresh_from_db()
        self.assertEqual(len(room.slots), 2)
        self.assertEqual(self.client.post(url, {**data, "slots-0-time": "28:60"}).status_code, 200)
        room.refresh_from_db()
        self.assertEqual(len(room.slots), 2)

    def test_end_time_validation_and_legacy_week(self):
        data = {**self.data, "slots-TOTAL_FORMS": 1, "slots-0-day": "2", "slots-0-time": "16:00"}
        for end in ("", "15:00", "16:00"):
            response = self.client.post(reverse("class_create"), {**data, "slots-0-end": end})
            self.assertIn("end", response.context["schedule"].forms[0].errors)
        self.assertFalse(Classroom.objects.exists())
        Classroom.objects.create(teacher=self.owner, name="Toán", mode="online", tuition=0,
                                 slots=[{"day": "1", "time": "08:00"}])
        page = self.client.get("/teacher/")
        self.assertContains(page, "Chưa có giờ kết thúc")
        self.assertContains(page, 'class="free"', count=6)

    def test_hour_grid_and_overlaps(self):
        for name, start, end in [
            ("Sớm", "06:15", "07:15"), ("A", "16:30", "18:00"),
            ("B", "17:00", "18:00"), ("C", "18:00", "19:30"), ("Muộn", "21:00", "22:15"),
        ]:
            Classroom.objects.create(teacher=self.owner, name=name, mode="online", tuition=0,
                                    slots=[{"day": "1", "time": start, "end": end}])
        response = self.client.get("/teacher/")
        self.assertEqual(response.context["hours"][0], "06:00")
        self.assertEqual(response.context["hours"][-1], "23:00")
        lessons = response.context["sessions"]
        self.assertEqual([s.lanes for s in lessons], [1, 2, 2, 1, 1])
        self.assertEqual([s.lane for s in lessons], [0, 0, 1, 0, 0])
        self.assertEqual(lessons[1].top, 630)
        self.assertEqual(lessons[1].minutes, 90)
        self.assertContains(response, "5 buổi · 6 giờ 15 phút")

    def test_roster_links_and_scope(self):
        from apps.enrollments.models import Enrollment

        room = Classroom.objects.create(teacher=self.owner, name="Toán 8", tuition=0, mode="online",
                                        slots=[{"day": "1", "time": "08:00", "end": "09:30"}])
        other = Classroom.objects.create(teacher=self.owner, name="Toán 9", tuition=0, mode="offline")
        for name, classroom, status in [("Lan", room, "active"), ("Minh", other, "active"),
                                        ("An", room, "pending"), ("Hoa", room, "removed")]:
            student = Student.objects.create(user=User.objects.create_user(name), full_name=name)
            Enrollment.objects.create(student=student, classroom=classroom, status=status)
        url = reverse("class_members", args=[room.pk])
        self.assertContains(self.client.get("/teacher/"), f'href="{url}"', count=3)
        page = self.client.get(url)
        self.assertContains(page, "<b>Lan</b>")
        for name in ("Minh", "An", "Hoa"):
            self.assertNotContains(page, f"<b>{name}</b>")
        self.assertContains(self.client.get(url + "?add=1"), "Chọn tài khoản")
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_name_only_credentials_and_password_change(self):
        room = Classroom.objects.create(teacher=self.owner, name="Toán", tuition=0, mode="online")
        url = reverse("class_new_student", args=[room.pk])
        page = self.client.get(url)
        self.assertContains(page, 'name="full_name"')
        for field in ("username", "password1", "password2"):
            self.assertNotContains(page, f'name="{field}"')
        self.assertTrue(self.client.post(url, {"full_name": "  "}).context["form"].errors)
        page = self.client.post(url, {"full_name": "  Đặng   Minh Hà  ", "is_superuser": "on"})
        student = Student.objects.get()
        password = page.context["initial_password"]
        self.assertEqual(student.full_name, "Đặng Minh Hà")
        self.assertEqual(student.user.username, "dangminhha")
        self.assertFalse(student.user.is_superuser or student.user.is_staff)
        self.assertIn("no-store", page["Cache-Control"])
        self.assertContains(page, password)
        self.assertNotContains(self.client.get(reverse("class_members", args=[room.pk])), password)
        duplicate = self.client.post(url, {"full_name": "ĐẶNG   MINH HÀ"})
        self.assertContains(duplicate, "Họ tên này đã tồn tại")
        self.assertEqual(Student.objects.count(), 1)
        another = self.client.post(url, {"full_name": "Dang Minh Ha"})
        self.assertNotEqual(another.context["initial_password"], password)
        self.assertNotEqual(another.context["student"].user.username, student.user.username)
        self.client.logout()
        auth = {"username": student.user.username, "password": password}
        page = self.client.post("/login/", auth, follow=True)
        self.assertContains(page, "/student/password/")
        self.assertContains(self.client.get("/student/password/"), "Tài khoản học sinh")
        new = "New-Study!2026-73"
        self.assertRedirects(self.client.post("/student/password/", {
            "old_password": password, "new_password1": new, "new_password2": new,
        }), "/student/")
        self.client.logout()
        self.assertFalse(self.client.login(**auth))
        self.assertTrue(self.client.login(username=student.user.username, password=new))

    def test_duplicate_across_classes_and_registration(self):
        from django.db import IntegrityError, transaction
        student = Student.objects.create(user=User.objects.create_user("lan"), full_name="Nguyễn Lan")
        room = Classroom.objects.create(teacher=self.owner, name="Toán", tuition=0, mode="online")
        url = reverse("class_new_student", args=[room.pk])
        self.assertContains(self.client.post(url, {"full_name": "Nguyễn Lan"}), "đã tồn tại")
        self.assertFalse(room.enrollment_set.exists())
        with self.assertRaises(IntegrityError), transaction.atomic():
            Student.objects.create(user=User.objects.create_user("otherlan"), full_name="NGUYỄN LAN")
        self.client.logout()
        page = self.client.post("/register/", {
            "full_name": student.full_name, "username": "another@example.org",
            "password1": "Good-Study!9876", "password2": "Good-Study!9876",
        })
        self.assertContains(page, "Không thể đăng ký")
        self.assertFalse(User.objects.filter(username="another@example.org").exists())
