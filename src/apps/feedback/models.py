from django.db import models


class Feedback(models.Model):
    session = models.ForeignKey("class_sessions.LessonSession", on_delete=models.PROTECT)
    enrollment = models.ForeignKey("enrollments.Enrollment", on_delete=models.PROTECT, null=True, blank=True)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('session', 'enrollment'), name="private_feedback"),
            models.UniqueConstraint(fields=('session',), name="general_feedback", condition=models.Q(enrollment__isnull=True)),
        ]
