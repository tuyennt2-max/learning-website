from contextlib import contextmanager

from django.db import connection, transaction


@contextmanager
def audited_change(actor):
    """Gắn người thực hiện vào các thay đổi trong giao dịch PostgreSQL."""
    if not actor.is_authenticated or actor.pk is None:
        raise ValueError("Cần tài khoản đã đăng nhập")
    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute("SELECT current_setting('learning.actor_id', true)")
        previous = cursor.fetchone()[0] or ""
        cursor.execute("SELECT set_config('learning.actor_id', %s, true)", [str(actor.pk)])
        yield
        cursor.execute("SELECT set_config('learning.actor_id', %s, true)", [previous])
