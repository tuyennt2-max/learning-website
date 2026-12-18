from unicodedata import normalize

from django.db import models
from django.db.models.functions import Lower


def normalize_name(name):
    return normalize("NFC", " ".join(name.split()))


class Student(models.Model):
    user = models.OneToOneField("accounts.User", on_delete=models.PROTECT)
    full_name = models.CharField(max_length=150)
    birth_date = models.DateField(null=True, blank=True)
    school = models.CharField(max_length=200, blank=True)
    school_class = models.CharField(max_length=50, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(Lower("full_name"), name="student_unique_name")]

    def save(self, *args, **kwargs):
        self.full_name = normalize_name(self.full_name)
        super().save(*args, **kwargs)


class StudentPrivate(models.Model):
    student = models.OneToOneField("students.Student", on_delete=models.PROTECT)
    parent_phone = models.CharField(max_length=20, blank=True)
    internal_notes = models.TextField(blank=True)
