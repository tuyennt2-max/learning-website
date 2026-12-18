from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def account_role(user):
    if user.is_active and user.is_staff and user.is_superuser:
        return "teacher"
    if user.is_active and not user.is_staff and not user.is_superuser and hasattr(user, "student"):
        return "student"
    raise PermissionDenied


def require_role(role):
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if account_role(request.user) != role:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapped
    return decorator
