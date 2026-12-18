from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView, TemplateView

admin.site.site_header = "Quản lý lớp học"
urlpatterns = [
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("", include("apps.accounts.urls")),
    path("teacher/classes/", include("apps.classes.urls")),
    path("admin/", admin.site.urls),
    # Old bookmarks now follow the signed-in user's role.
    path("demo/", RedirectView.as_view(pattern_name="account")),
    path("demo/teacher/", RedirectView.as_view(pattern_name="account")),
]
