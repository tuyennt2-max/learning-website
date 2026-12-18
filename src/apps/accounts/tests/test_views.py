from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase


class WebsiteTests(TestCase):
    def test_home_and_admin(self):
        self.assertContains(self.client.get("/"), "Lớp học của tôi")
        self.assertRedirects(self.client.get("/admin/"), "/admin/login/?next=/admin/")

    def test_postgres_and_user(self):
        self.assertEqual(connection.vendor, "postgresql")
        model = get_user_model()
        self.assertEqual(model._meta.label, "accounts.User")
        user = model.objects.create_user(username="student", password="test-password")
        self.assertTrue(user.check_password("test-password"))
        self.client.force_login(user)
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        teacher = model.objects.create_superuser(username="teacher", password="test-password")
        self.client.force_login(teacher)
        self.assertEqual(self.client.get("/admin/").status_code, 200)
