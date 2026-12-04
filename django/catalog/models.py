from django.db import models
from django.db.models import Q, F
from django.core.validators import URLValidator

https_only = URLValidator(schemes=["https"])


class Chapter(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=180)
    city = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    website_url = models.URLField(blank=True, validators=[https_only])
    verified_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name


class Event(models.Model):
    class Format(models.TextChoices):
        IN_PERSON = "in_person", "Tatap muka"
        ONLINE = "online", "Daring"
        HYBRID = "hybrid", "Hibrida"

    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Terjadwal"
        CANCELLED = "cancelled", "Dibatalkan"
        POSTPONED = "postponed", "Ditunda"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Ramah pemula"
        INTERMEDIATE = "intermediate", "Menengah"
        ALL = "all", "Semua tingkat"

    chapter = models.ForeignKey(
        Chapter, null=True, blank=True, on_delete=models.SET_NULL
    )
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=200)
    summary = models.TextField()
    starts_at = models.DateTimeField(
        null=True, blank=True, help_text="Masukkan waktu dalam WIB pada admin lokal."
    )
    ends_at = models.DateTimeField(null=True, blank=True)
    timezone = models.CharField(max_length=64, default="Asia/Jakarta")
    format = models.CharField(max_length=12, choices=Format.choices)
    audience_level = models.CharField(
        max_length=12, choices=Level.choices, default=Level.ALL
    )
    city = models.CharField(max_length=100, blank=True)
    venue = models.CharField(max_length=200, blank=True)
    rsvp_url = models.URLField(blank=True, validators=[https_only])
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.SCHEDULED
    )
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["starts_at", "chapter"], name="catalog_event_start_idx"
            )
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(ends_at__isnull=True)
                | (Q(starts_at__isnull=False) & Q(ends_at__gt=F("starts_at"))),
                name="end_after_start",
            ),
            models.CheckConstraint(
                condition=Q(published_at__isnull=True)
                | Q(starts_at__isnull=False)
                | Q(status__in=["cancelled", "postponed"]),
                name="public_event_has_time",
            ),
        ]

    def __str__(self):
        return self.title


class ArchiveEntry(models.Model):
    class Category(models.TextChoices):
        ARTICLE = "article", "Artikel"
        NEWS = "community_news", "Kabar komunitas"
        ANNOUNCEMENT = "event_announcement", "Pengumuman"
        RECAP = "event_recap", "Laporan acara"
        MATERIALS = "event_materials", "Materi"
        JOB = "job", "Lowongan"
        RESOURCE = "resource", "Panduan"
        PAGE = "site_page", "Halaman"

    event = models.ForeignKey(Event, null=True, blank=True, on_delete=models.SET_NULL)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=24, choices=Category.choices)
    title = models.CharField(max_length=200)
    summary = models.TextField()
    body_markdown = models.TextField(blank=True)
    original_date = models.DateField(null=True, blank=True, db_index=True)
    published_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.title


class SourceRecord(models.Model):
    platform = models.CharField(
        max_length=20, choices=[(k, k) for k in ("blogger", "meetup", "luma", "other")]
    )
    external_id = models.CharField(max_length=220)
    canonical_url = models.URLField(
        max_length=500, unique=True, validators=[https_only]
    )
    fetched_at = models.DateTimeField(auto_now_add=True)
    event = models.ForeignKey(Event, null=True, blank=True, on_delete=models.CASCADE)
    archive_entry = models.ForeignKey(
        ArchiveEntry, null=True, blank=True, on_delete=models.CASCADE
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["platform", "external_id"], name="unique_external_record"
            ),
            models.CheckConstraint(
                condition=Q(event__isnull=False, archive_entry__isnull=True)
                | Q(event__isnull=True, archive_entry__isnull=False),
                name="source_has_one_target",
            ),
        ]


class LegacyRedirect(models.Model):
    old_path = models.CharField(max_length=500, unique=True)
    event = models.ForeignKey(Event, null=True, blank=True, on_delete=models.CASCADE)
    archive_entry = models.ForeignKey(
        ArchiveEntry, null=True, blank=True, on_delete=models.CASCADE
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(event__isnull=False, archive_entry__isnull=True)
                | Q(event__isnull=True, archive_entry__isnull=False),
                name="redirect_has_one_target",
            )
        ]


class EventResource(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="resources")
    label = models.CharField(max_length=160)
    kind = models.CharField(
        max_length=12,
        choices=[(k, k) for k in ("slides", "video", "code", "notes", "other")],
    )
    url = models.URLField(max_length=500, validators=[https_only])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["event", "url"], name="resource_per_event")
        ]
