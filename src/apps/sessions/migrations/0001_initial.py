from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('classes', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="LessonSession",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("classroom", models.ForeignKey("classes.Classroom", on_delete=models.PROTECT)),
                ("starts_at", models.DateTimeField()),
                ("content", models.TextField(blank=True)),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=('classroom', 'starts_at'), name="session_start"),
            ]},
        ),
    ]
