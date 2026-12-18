from django.db import models


class AuditLog(models.Model):
    actor = models.ForeignKey("accounts.User", on_delete=models.PROTECT, null=True, blank=True)
    action = models.CharField(max_length=12)
    table_name = models.CharField(max_length=100)
    record_id = models.BigIntegerField()
    before = models.JSONField(null=True)
    after = models.JSONField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
