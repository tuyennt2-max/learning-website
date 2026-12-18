from django.db import models


class LessonSession(models.Model):
    classroom = models.ForeignKey("classes.Classroom", on_delete=models.PROTECT)
    starts_at = models.DateTimeField()
    content = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('classroom', 'starts_at'), name="session_start"),
        ]
