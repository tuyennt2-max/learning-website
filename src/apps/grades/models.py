from django.db import models


class Grade(models.Model):
    session = models.ForeignKey("class_sessions.LessonSession", on_delete=models.PROTECT)
    enrollment = models.ForeignKey("enrollments.Enrollment", on_delete=models.PROTECT)
    category = models.CharField(max_length=80)
    score = models.DecimalField(max_digits=6, decimal_places=2)
    weight = models.DecimalField(max_digits=5, decimal_places=2, default=1)
    source = models.CharField(max_length=24, choices=[('online', 'Online'), ('offline', 'Offline')])
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(score__gte=0, weight__gt=0), name="grade_values"),
        ]
