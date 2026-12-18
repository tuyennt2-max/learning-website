from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('accounts', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Student",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("user", models.OneToOneField("accounts.User", on_delete=models.PROTECT)),
                ("full_name", models.CharField(max_length=150)),
                ("birth_date", models.DateField(null=True, blank=True)),
                ("school", models.CharField(max_length=200, blank=True)),
                ("school_class", models.CharField(max_length=50, blank=True)),
                ("phone", models.CharField(max_length=20, blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="StudentPrivate",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("student", models.OneToOneField("students.Student", on_delete=models.PROTECT)),
                ("parent_phone", models.CharField(max_length=20, blank=True)),
                ("internal_notes", models.TextField(blank=True)),
            ],
        ),
    ]
