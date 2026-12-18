from pathlib import Path

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import StaticFilesStorage


class DevelopmentStaticFilesStorage(StaticFilesStorage):
    """Refresh local styles and scripts when their source files change."""

    def url(self, name):
        url = super().url(name)
        if name.endswith((".css", ".js")):
            source = finders.find(name)
            if source:
                return f"{url}?v={Path(source).stat().st_mtime_ns}"
        return url
