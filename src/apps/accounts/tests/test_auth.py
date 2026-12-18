from django.core import mail
from django.core.cache import cache
from django.test import Client, TestCase, override_settings

from apps.accounts.models import User
from apps.students.models import Student


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class AuthenticationTests(TestCase):
    password = "Study!river26-Delta"

    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def register(self, name="An@Example.com"):
        return self.client.post("/register/", {
            "username": name, "full_name": "Nguyễn An",
            "password1": self.password, "password2": self.password,
            "is_staff": "on", "is_superuser": "on",
        })

    def test_public_registration(self):
        self.assertRedirects(self.register(), "/student/")
        user = User.objects.get()
        self.assertFalse(user.is_staff or user.is_superuser)
        self.assertEqual(user.email, "an@example.com")
        self.assertTrue(user.check_password(self.password))
        self.assertContains(self.client.get("/student/"), "Nguyễn An")
        self.assertEqual(self.client.get("/teacher/").status_code, 403)
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        self.assertEqual(self.client.get("/logout/").status_code, 405)
        self.assertRedirects(self.client.post("/logout/"), "/")
        self.assertRedirects(self.client.get("/student/"), "/login/?next=/student/")
        self.assertContains(self.register("an@example.com"), "đã tồn tại")
        self.assertEqual(Student.objects.count(), 1)

    def test_phone(self):
        self.assertContains(self.register("abc"), "số di động")
        self.assertRedirects(self.register("+84 912 345 678"), "/student/")
        self.assertEqual(Student.objects.get().phone, "0912345678")
        self.client.logout()
        self.assertContains(self.register("0912345678"), "đã tồn tại")
        response = self.client.post("/login/", {
            "username": "0912-345-678", "password": self.password,
            "next": "https://example.org/",
        }, follow=True)
        self.assertEqual(response.redirect_chain[-1][0], "/student/")

    def test_teacher_and_unassigned(self):
        User.objects.create_superuser("teacher", password=self.password)
        response = self.client.post("/login/", {
            "username": "teacher", "password": self.password,
        }, follow=True)
        self.assertContains(response, "Vào trang quản trị")
        self.assertEqual(self.client.get("/student/").status_code, 403)
        self.client.force_login(User.objects.create_user("other"))
        self.assertEqual(self.client.get("/account/").status_code, 403)

    def test_lockout(self):
        User.objects.create_superuser("teacher", password=self.password)
        for _ in range(5):
            self.assertFalse(self.client.login(username="teacher", password="wrong"))
        self.assertFalse(self.client.login(username="teacher", password=self.password))
        cache.clear()
        self.assertTrue(self.client.login(username="teacher", password=self.password))

    def test_reset(self):
        self.register()
        self.client.logout()
        response = self.client.post("/password/reset/", {"email": "an@example.com"})
        self.assertRedirects(response, "/password/sent/")
        link = next(line for line in mail.outbox[0].body.splitlines() if line.startswith("http"))
        url = self.client.get(link).url
        new = "Another-strong!Test987"
        self.assertRedirects(self.client.post(url, {"new_password1": new, "new_password2": new}),
                             "/password/complete/")
        self.assertTrue(self.client.login(username="an@example.com", password=new))

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        for path in ("/register/", "/login/", "/logout/", "/password/reset/"):
            self.assertEqual(client.post(path).status_code, 403)


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class TeacherPasswordTests(TestCase):
    url = "/teacher/password/"

    def setUp(self):
        self.data = dict(old_password="Study!river26-Delta", new_password1="Stars_47-Summer!",
                         new_password2="Stars_47-Summer!")
        self.teacher = User.objects.create_superuser("teacher", password=self.data["old_password"])
        self.client.force_login(self.teacher)

    def test_change_keeps_current_session(self):
        other = Client()
        other.force_login(self.teacher)
        page = self.client.get(self.url)
        self.assertContains(page, "Xác nhận mật khẩu mới")
        result = self.client.post(self.url, self.data, follow=True)
        self.assertContains(result, "Đã đổi mật khẩu thành công.")
        self.assertEqual(result.resolver_match.url_name, "teacher")
        self.assertEqual(self.client.get("/teacher/").status_code, 200)
        self.assertEqual(other.get("/teacher/").status_code, 302)
        self.teacher.refresh_from_db()
        self.assertFalse(self.teacher.check_password(self.data["old_password"]))
        self.assertTrue(self.teacher.check_password(self.data["new_password1"]))

    def test_reject_invalid_changes(self):
        for changes in (dict(old_password="bad"), dict(new_password2="other"),
                        dict(new_password1="123", new_password2="123"),
                        dict(new_password1=self.data["old_password"], new_password2=self.data["old_password"])):
            result = self.client.post(self.url, {**self.data, **changes})
            self.assertTrue(result.context["form"].errors)
        self.teacher.refresh_from_db()
        self.assertTrue(self.teacher.check_password(self.data["old_password"]))

    def test_teacher_only(self):
        self.client.logout()
        self.assertRedirects(self.client.get(self.url), "/login/?next=/teacher/password/")
        user = User.objects.create_user("student")
        Student.objects.create(user=user, full_name="An")
        self.client.force_login(user)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, self.data).status_code, 403)
