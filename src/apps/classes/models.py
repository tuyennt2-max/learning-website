from django.db import models


class Classroom(models.Model):
    teacher = models.ForeignKey("accounts.User", on_delete=models.PROTECT)
    name = models.CharField(max_length=150)
    mode = models.CharField(max_length=24, choices=[('online', 'Online'), ('offline', 'Offline')])
    schedule = models.TextField(blank=True)
    slots = models.JSONField(default=list, blank=True)
    tuition = models.PositiveBigIntegerField()
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)


    @property
    def hue(self):
        return (158 + (self.pk - 1) * 137) % 360


class InviteCode(models.Model):
    classroom = models.ForeignKey("classes.Classroom", on_delete=models.PROTECT)
    code = models.CharField(max_length=32, unique=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    max_uses = models.PositiveIntegerField(null=True, blank=True)
    uses = models.PositiveIntegerField(default=0)
    enabled = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(uses__lte=models.F("max_uses"), max_uses__gt=0), name="invite_capacity"),
        ]
