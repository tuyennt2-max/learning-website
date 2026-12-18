from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('classes', '0001_initial'), ('students', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Enrollment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("student", models.ForeignKey("students.Student", on_delete=models.PROTECT)),
                ("classroom", models.ForeignKey("classes.Classroom", on_delete=models.PROTECT)),
                ("status", models.CharField(max_length=24, choices=[('pending', 'Chờ duyệt'), ('active', 'Đang học'), ('removed', 'Đã rời')], default="pending")),
                ("joined_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=('classroom', 'student'), name="one_membership"),
            ]},
        ),
    ]
