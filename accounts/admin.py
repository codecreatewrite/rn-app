from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Cohort,User
@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display=("name","year_label","is_active")
    list_filter=("is_active",)
@admin.register(User)
class RNUserAdmin(UserAdmin):
    fieldsets=UserAdmin.fieldsets+(("RN Collective",{"fields":("cohort","display_name")}),)
    list_display=UserAdmin.list_display+("cohort",)
