from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('accounts', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Classroom",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("teacher", models.ForeignKey("accounts.User", on_delete=models.PROTECT)),
                ("name", models.CharField(max_length=150)),
                ("mode", models.CharField(max_length=24, choices=[('online', 'Online'), ('offline', 'Offline')])),
                ("schedule", models.TextField(blank=True)),
                ("tuition", models.PositiveBigIntegerField()),
                ("description", models.TextField(blank=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="InviteCode",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("classroom", models.ForeignKey("classes.Classroom", on_delete=models.PROTECT)),
                ("code", models.CharField(max_length=32, unique=True)),
                ("expires_at", models.DateTimeField(null=True, blank=True)),
                ("max_uses", models.PositiveIntegerField(null=True, blank=True)),
                ("uses", models.PositiveIntegerField(default=0)),
                ("enabled", models.BooleanField(default=True)),
            ],
            options={"constraints": [
                models.CheckConstraint(condition=models.Q(uses__lte=models.F("max_uses"), max_uses__gt=0), name="invite_capacity"),
            ]},
        ),
    ]
