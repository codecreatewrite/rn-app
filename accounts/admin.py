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


# Failed-login logs contain account names and IP addresses; keep them owner-only.
from axes.models import AccessAttempt, AccessLog


for axes_model in (AccessAttempt, AccessLog):
    if axes_model in admin.site._registry:
        admin.site.unregister(axes_model)
    admin.site.register(axes_model, type(
        f"{axes_model.__name__}OwnerAdmin",
        (SuperuserOnlyAdminMixin, admin.ModelAdmin),
        {},
    ))
