from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('class_sessions', '0001_initial'), ('enrollments', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Feedback",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("session", models.ForeignKey("class_sessions.LessonSession", on_delete=models.PROTECT)),
                ("enrollment", models.ForeignKey("enrollments.Enrollment", on_delete=models.PROTECT, null=True, blank=True)),
                ("body", models.TextField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=('session', 'enrollment'), name="private_feedback"),
                models.UniqueConstraint(fields=('session',), name="general_feedback", condition=models.Q(enrollment__isnull=True)),
            ]},
        ),
    ]
