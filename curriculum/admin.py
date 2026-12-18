from django.contrib import admin
from .models import Track, Subject, Topic

class SubjectInline(admin.TabularInline):
    model = Subject
    extra = 0

class TopicInline(admin.TabularInline):
    model = Topic
    extra = 0

@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "display_order")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SubjectInline]

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "track", "is_active", "display_order")
    list_filter = ("track", "is_active")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [TopicInline]

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "is_published", "display_order", "estimated_minutes")
    list_filter = ("is_published", "subject__track", "subject")
    search_fields = ("title", "summary", "learning_objectives")
    prepopulated_fields = {"slug": ("title",)}
