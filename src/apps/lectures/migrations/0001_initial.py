from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('class_sessions', '0001_initial'), ('enrollments', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Lecture",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("session", models.ForeignKey("class_sessions.LessonSession", on_delete=models.PROTECT)),
                ("title", models.CharField(max_length=250)),
                ("description", models.TextField(blank=True)),
                ("position", models.PositiveIntegerField(default=1)),
                ("object_key", models.CharField(max_length=1024)),
                ("published", models.BooleanField(default=False)),
                ("opens_at", models.DateTimeField(null=True, blank=True)),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=('session', 'position'), name="lecture_order"),
            ]},
        ),
        migrations.CreateModel(
            name="Attachment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("lecture", models.ForeignKey("lectures.Lecture", on_delete=models.PROTECT)),
                ("name", models.CharField(max_length=255)),
                ("object_key", models.CharField(max_length=1024)),
            ],
        ),
        migrations.CreateModel(
            name="WatchProgress",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("lecture", models.ForeignKey("lectures.Lecture", on_delete=models.PROTECT)),
                ("enrollment", models.ForeignKey("enrollments.Enrollment", on_delete=models.PROTECT)),
                ("percent", models.PositiveSmallIntegerField(default=0)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=('lecture', 'enrollment'), name="one_progress"),
                models.CheckConstraint(condition=models.Q(percent__lte=100), name="progress_range"),
            ]},
        ),
    ]
