from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from django.db.models import F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .models import ArchiveEntry, Chapter, Event, LegacyRedirect


def public(model):
    return model.objects.filter(published_at__lte=timezone.now())


def query(request, key):
    return request.GET.get(key, "").strip()[:160]


def with_local_time(event):
    if event.starts_at:
        try:
            tz = ZoneInfo(event.timezone)
        except (ValueError, ZoneInfoNotFoundError):
            tz = ZoneInfo("Asia/Jakarta")
        event.local_start = timezone.localtime(event.starts_at, tz)
    return event


def home(request):
    upcoming = (
        public(Event)
        .filter(starts_at__gte=timezone.now(), status=Event.Status.SCHEDULED)
        .order_by("starts_at", "pk")[:3]
    )
    return render(
        request,
        "home.html",
        {
            "events": [with_local_time(x) for x in upcoming],
            "entries": public(ArchiveEntry).order_by(
                F("original_date").desc(nulls_last=True), "pk"
            )[:3],
        },
    )


def events(request):
    q, city, fmt, level, period = [
        query(request, k) for k in ("q", "kota", "format", "tingkat", "periode")
    ]
    base = public(Event)
    rows = base
    now = timezone.now()
    if period == "lampau":
        rows = rows.filter(
            Q(ends_at__lt=now) | Q(ends_at__isnull=True, starts_at__lt=now)
        ).order_by("-starts_at", "pk")
    elif period == "perubahan":
        rows = rows.exclude(status=Event.Status.SCHEDULED).order_by(
            F("starts_at").desc(nulls_last=True), "pk"
        )
    else:
        rows = rows.filter(
            Q(ends_at__gte=now) | Q(ends_at__isnull=True, starts_at__gte=now)
        ).order_by("starts_at", "pk")
    if city:
        rows = rows.filter(city=city)
    if fmt:
        rows = rows.filter(format=fmt)
    if level:
        rows = rows.filter(audience_level=level)
    if q:
        rows = rows.filter(Q(title__icontains=q) | Q(summary__icontains=q))
    return render(
        request,
        "events.html",
        {
            "events": [with_local_time(x) for x in rows],
            "q": q,
            "city": city,
            "fmt": fmt,
            "level": level,
            "period": period,
            "cities": base.exclude(city="")
            .values_list("city", flat=True)
            .order_by("city")
            .distinct(),
            "formats": Event.Format.choices,
            "levels": Event.Level.choices,
        },
    )


def event_detail(request, slug):
    event = with_local_time(get_object_or_404(public(Event), slug=slug))
    allow_rsvp = (
        event.status == Event.Status.SCHEDULED
        and event.starts_at
        and event.starts_at >= timezone.now()
    )
    return render(request, "detail.html", {"event": event, "allow_rsvp": allow_rsvp})


def chapters(request):
    rows = Chapter.objects.filter(verified_at__lte=timezone.now()).order_by(
        "city", "name"
    )
    q = query(request, "q")
    if q:
        rows = rows.filter(Q(name__icontains=q) | Q(city__icontains=q))
    return render(request, "chapters.html", {"chapters": rows, "q": q})


def archive(request):
    rows = public(ArchiveEntry)
    years = sorted({d.year for d in rows.dates("original_date", "year")}, reverse=True)
    year, category, q = [query(request, k) for k in ("tahun", "kategori", "q")]
    if year == "tanpa-tanggal":
        rows = rows.filter(original_date__isnull=True)
    elif (
        len(year) == 4 and year.isascii() and year.isdigit() and 1 <= int(year) <= 9999
    ):
        rows = rows.filter(original_date__year=int(year))
    if category:
        rows = rows.filter(category=category)
    if q:
        rows = rows.filter(Q(title__icontains=q) | Q(summary__icontains=q))
    return render(
        request,
        "archive.html",
        {
            "entries": rows.order_by(F("original_date").desc(nulls_last=True), "pk"),
            "years": [str(y) for y in years],
            "year": year,
            "category": category,
            "categories": ArchiveEntry.Category.choices,
            "q": q,
        },
    )


def archive_detail(request, slug):
    entry = get_object_or_404(public(ArchiveEntry), slug=slug)
    event = public(Event).filter(pk=entry.event_id).first() if entry.event_id else None
    return render(request, "detail.html", {"entry": entry, "related_event": event})


def legacy(request, old_path):
    mapping = get_object_or_404(LegacyRedirect, old_path="/" + old_path)
    if mapping.event_id:
        event = get_object_or_404(public(Event), pk=mapping.event_id)
        return redirect("event_detail", slug=event.slug, permanent=True)
    if mapping.archive_entry_id:
        entry = get_object_or_404(public(ArchiveEntry), pk=mapping.archive_entry_id)
        return redirect("archive_detail", slug=entry.slug, permanent=True)
    raise Http404


def contribute(request):
    return render(
        request,
        "text_page.html",
        {
            "title": "Ajukan acara",
            "body": "Siapkan judul, deskripsi, kota, zona waktu, dan tautan pendaftaran. Hubungi pengurus; formulir publik belum aktif.",
        },
    )


def conduct(request):
    return render(
        request,
        "text_page.html",
        {
            "title": "Kode Etik",
            "body": "Kanal pelaporan resmi perlu diverifikasi oleh pengurus sebelum situs dipublikasikan.",
        },
    )
