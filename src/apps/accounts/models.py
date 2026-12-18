from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Tài khoản dùng chung cho giáo viên và học sinh."""
