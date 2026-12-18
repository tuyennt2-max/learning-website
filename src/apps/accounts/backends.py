from hashlib import sha256

from django.contrib.auth.backends import ModelBackend
from django.core.cache import cache


class LimitedBackend(ModelBackend):
    """Count failed password checks for both public and admin logins."""
    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or password is None:
            return None
        key = "login:" + sha256(username.casefold().encode()).hexdigest()
        if cache.get(key, 0) >= 5:
            return None
        user = super().authenticate(request, username=username, password=password, **kwargs)
        if user:
            cache.delete(key)
        elif not cache.add(key, 1, timeout=300):
            try:
                cache.incr(key)
            except ValueError:
                cache.add(key, 1, timeout=300)
        return user
