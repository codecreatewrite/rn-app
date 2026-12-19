from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Cohort, User


@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display = ("name", "year_label", "is_active")
    list_filter = ("is_active",)

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(User)
class RNUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("RN Collective", {"fields": ("cohort", "display_name")}),)
    list_display = UserAdmin.list_display + ("cohort",)
