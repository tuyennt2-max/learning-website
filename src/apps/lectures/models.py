from django.db import models


class Lecture(models.Model):
    session = models.ForeignKey("class_sessions.LessonSession", on_delete=models.PROTECT)
    title = models.CharField(max_length=250)
    description = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=1)
    object_key = models.CharField(max_length=1024)
    published = models.BooleanField(default=False)
    opens_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('session', 'position'), name="lecture_order"),
        ]


class Attachment(models.Model):
    lecture = models.ForeignKey("lectures.Lecture", on_delete=models.PROTECT)
    name = models.CharField(max_length=255)
    object_key = models.CharField(max_length=1024)


class WatchProgress(models.Model):
    lecture = models.ForeignKey("lectures.Lecture", on_delete=models.PROTECT)
    enrollment = models.ForeignKey("enrollments.Enrollment", on_delete=models.PROTECT)
    percent = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('lecture', 'enrollment'), name="one_progress"),
            models.CheckConstraint(condition=models.Q(percent__lte=100), name="progress_range"),
        ]
