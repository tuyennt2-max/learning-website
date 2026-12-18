import secrets

from django.db import IntegrityError, transaction
from django.utils.text import slugify

from apps.accounts.models import User
from .models import Student


@transaction.atomic
def create_student(full_name):
    base = slugify(full_name.lower().replace("đ", "d")).replace("-", "")[:140]
    if not base or not base[0].isalpha():
        base = "hs" + base
    password = secrets.token_urlsafe(15)
    username = base
    for _ in range(10):
        if not User.objects.filter(username__iexact=username).exists():
            try:
                with transaction.atomic():
                    user = User.objects.create_user(username=username, password=password)
            except IntegrityError:
                if not User.objects.filter(username=username).exists():
                    raise
            else:
                student = Student.objects.create(user=user, full_name=full_name)
                return student, password
        username = base + str(secrets.randbelow(9000) + 1000)
    raise RuntimeError("Không thể tạo tên đăng nhập duy nhất.")
