from unicodedata import normalize

from django.db import migrations, models
from django.db.models.functions import Lower


def normalize_existing(apps, schema_editor):
    students = apps.get_model("students", "Student").objects.using(schema_editor.connection.alias)
    for student in students.iterator():
        name = normalize("NFC", " ".join(student.full_name.split()))
        if name != student.full_name:
            students.filter(pk=student.pk).update(full_name=name)


class Migration(migrations.Migration):
    dependencies = [("students", "0001_initial")]
    operations = [
        migrations.RunPython(normalize_existing, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="student",
            constraint=models.UniqueConstraint(Lower("full_name"), name="student_unique_name"),
        ),
    ]
