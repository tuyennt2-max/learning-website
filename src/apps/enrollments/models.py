from django.db import models


class Enrollment(models.Model):
    student = models.ForeignKey("students.Student", on_delete=models.PROTECT)
    classroom = models.ForeignKey("classes.Classroom", on_delete=models.PROTECT)
    status = models.CharField(max_length=24, choices=[('pending', 'Chờ duyệt'), ('active', 'Đang học'), ('removed', 'Đã rời')], default="pending")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('classroom', 'student'), name="one_membership"),
        ]
