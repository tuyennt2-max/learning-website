from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('class_sessions', '0001_initial'), ('enrollments', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Attendance",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("session", models.ForeignKey("class_sessions.LessonSession", on_delete=models.PROTECT)),
                ("enrollment", models.ForeignKey("enrollments.Enrollment", on_delete=models.PROTECT)),
                ("status", models.CharField(max_length=24, choices=[('present', 'Có mặt'), ('excused', 'Vắng có phép'), ('absent', 'Vắng không phép'), ('late', 'Đi muộn')])),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=('session', 'enrollment'), name="one_attendance"),
            ]},
        ),
    ]
