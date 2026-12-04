from django.contrib import admin
from .models import (
    ArchiveEntry,
    Chapter,
    Event,
    EventResource,
    LegacyRedirect,
    SourceRecord,
)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "city", "starts_at", "status", "published_at")
    list_filter = ("status", "format", "city")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(ArchiveEntry)
class ArchiveAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "original_date", "published_at")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}


admin.site.register([Chapter, EventResource, LegacyRedirect, SourceRecord])
