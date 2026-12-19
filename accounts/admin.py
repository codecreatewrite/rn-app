from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .admin_permissions import SuperuserOnlyAdminMixin
from .models import Cohort, User


@admin.register(Cohort)
class CohortAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("name", "year_label", "is_active")
    list_filter = ("is_active",)


@admin.register(User)
class RNUserAdmin(SuperuserOnlyAdminMixin, UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("RN Collective", {"fields": ("cohort", "display_name")}),)
    list_display = UserAdmin.list_display + ("cohort",)


# Failed-login records are sensitive and should be owner-only and immutable.
from axes.models import AccessAttempt, AccessLog


class AxesOwnerAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("username", "ip_address", "attempt_time")
    search_fields = ("username", "ip_address")
    list_filter = ("attempt_time",)

    def get_readonly_fields(self, request, obj=None):
        return tuple(field.name for field in self.model._meta.fields)

    def has_add_permission(self, request):
        return False


for axes_model in (AccessAttempt, AccessLog):
    if axes_model in admin.site._registry:
        admin.site.unregister(axes_model)
    admin.site.register(axes_model, AxesOwnerAdmin)
