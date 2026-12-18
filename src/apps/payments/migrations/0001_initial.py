from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [('accounts', '0001_initial'), ('enrollments', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="TuitionPeriod",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("enrollment", models.ForeignKey("enrollments.Enrollment", on_delete=models.PROTECT)),
                ("starts_on", models.DateField()),
                ("ends_on", models.DateField()),
                ("due_on", models.DateField()),
                ("amount", models.PositiveBigIntegerField()),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=('enrollment', 'starts_on'), name="one_period"),
                models.CheckConstraint(condition=models.Q(ends_on__gte=models.F("starts_on")), name="period_dates"),
            ]},
        ),
        migrations.CreateModel(
            name="Payment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("period", models.ForeignKey("payments.TuitionPeriod", on_delete=models.PROTECT)),
                ("amount", models.PositiveBigIntegerField()),
                ("method", models.CharField(max_length=24, choices=[('cash', 'Tiền mặt'), ('transfer', 'Chuyển khoản'), ('gateway', 'Cổng thanh toán')])),
                ("status", models.CharField(max_length=24, choices=[('pending', 'Chờ xác nhận'), ('confirmed', 'Đã xác nhận'), ('cancelled', 'Đã hủy')], default="pending")),
                ("reference", models.CharField(max_length=150, unique=True, null=True, blank=True)),
                ("confirmed_by", models.ForeignKey("accounts.User", on_delete=models.PROTECT, null=True, blank=True)),
                ("confirmed_at", models.DateTimeField(null=True, blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=('period',), name="one_confirmed", condition=models.Q(status="confirmed")),
                models.CheckConstraint(condition=models.Q(amount__gt=0), name="payment_positive"),
                models.CheckConstraint(condition=~models.Q(status="confirmed") | models.Q(confirmed_at__isnull=False, confirmed_by__isnull=False), name="manual_confirmation"),
            ]},
        ),
    ]
