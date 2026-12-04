import json
import re
from datetime import date, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from catalog.models import ArchiveEntry, Chapter, Event, LegacyRedirect, SourceRecord


class Command(BaseCommand):
    help = "Seed a new local prototype database with clearly labeled demo rows."

    def add_arguments(self, parser):
        parser.add_argument("--data-file", type=Path)

    @transaction.atomic
    def handle(self, *args, **kwargs):
        default = Path(__file__).with_name("sample.json")
        source = kwargs["data_file"] or default
        try:
            data = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise CommandError(
                f"Could not read seed data from {source}: {exc}"
            ) from exc
        now, tz = timezone.now(), ZoneInfo("Asia/Jakarta")
        chapters, events = {}, {}
        for c in data["chapters"]:
            row, _ = Chapter.objects.get_or_create(
                slug=c["city"].lower(),
                defaults={
                    "name": c["name"],
                    "city": c["city"],
                    "province": c["province"],
                    "verified_at": now,
                },
            )
            chapters[c["city"]] = row
        for e in data["events"]:
            match = re.search(r"\b(\d{1,2})\.(\d{2})\b", e.get("time", ""))
            clock = time(*map(int, match.groups())) if match else time(14)
            starts = (
                datetime.combine(date.fromisoformat(e["date"]), clock, tz)
                if e["date"]
                else None
            )
            obj, _ = Event.objects.get_or_create(
                slug=e["slug"],
                defaults=dict(
                    title=e["title"],
                    chapter=chapters.get(e["city"]),
                    summary=e["body"],
                    starts_at=starts,
                    city=e["city"],
                    venue=e["venue"],
                    format={
                        "Tatap muka": "in_person",
                        "Daring": "online",
                        "Hibrida": "hybrid",
                    }[e["format"]],
                    audience_level={
                        "Ramah pemula": "beginner",
                        "Menengah": "intermediate",
                        "Semua tingkat": "all",
                    }[e["level"]],
                    status="cancelled"
                    if e["status"].startswith("Dibatalkan")
                    else "scheduled",
                    published_at=None if e["phase"] == "proposed" else now,
                ),
            )
            events[e["slug"]] = obj
        for a in data["archive"]:
            obj, _ = ArchiveEntry.objects.get_or_create(
                slug=a["slug"],
                defaults=dict(
                    title=a["title"],
                    summary=a["summary"],
                    category={
                        "Pengumuman": "event_announcement",
                        "Panduan": "resource",
                        "Materi": "event_materials",
                    }[a["category"]],
                    original_date=date.fromisoformat(a["date"]) if a["date"] else None,
                    event=events.get(a["event"]),
                    published_at=now,
                ),
            )
            if a["source"]:
                platform = "blogger" if "python.or.id/" in a["source"] else "luma"
                SourceRecord.objects.get_or_create(
                    platform=platform,
                    external_id="demo-" + a["slug"],
                    defaults={"canonical_url": a["source"], "archive_entry": obj},
                )
            if a.get("legacy_path"):
                LegacyRedirect.objects.get_or_create(
                    old_path=a["legacy_path"], defaults={"archive_entry": obj}
                )
        self.stdout.write("Demo records available. Existing rows were not overwritten.")
