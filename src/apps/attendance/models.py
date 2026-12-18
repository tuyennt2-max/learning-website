from django.db import models


class Attendance(models.Model):
    session = models.ForeignKey("class_sessions.LessonSession", on_delete=models.PROTECT)
    enrollment = models.ForeignKey("enrollments.Enrollment", on_delete=models.PROTECT)
    status = models.CharField(max_length=24, choices=[('present', 'Có mặt'), ('excused', 'Vắng có phép'), ('absent', 'Vắng không phép'), ('late', 'Đi muộn')])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('session', 'enrollment'), name="one_attendance"),
        ]
