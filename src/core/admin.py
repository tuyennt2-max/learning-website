from django.contrib import admin
from django.contrib.admin.apps import AdminConfig


class SchoolAdminConfig(AdminConfig):
    default_site = "core.admin.SchoolSite"


class SchoolSite(admin.AdminSite):
    def get_app_list(self, request, app_label=None):
        groups = super().get_app_list(request, app_label)
        for group in groups:
            for entry in group["models"]:
                label = getattr(self.get_model_admin(entry["model"]), "label", None)
                if label:
                    entry["name"] = label
        return groups


class BrowseAdmin(admin.ModelAdmin):
    actions = None
    ordering = ("-pk",)
    list_per_page = 40

    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        return super().changelist_view(request, {"title": self.label, **(extra_context or {})})
