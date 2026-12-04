-- Fictional meetup/title/date. Safe to rerun after applying the schema.
BEGIN;
SET LOCAL search_path = python_id, public;
INSERT INTO chapter (slug, name, city, province) VALUES ('kota-contoh','Grup Python Contoh','Kota Contoh','Provinsi Contoh')
ON CONFLICT (slug) DO NOTHING;
INSERT INTO event (chapter_id,slug,title,summary,starts_at,ends_at,format,audience_level,city,published_at)
SELECT id,'demo-kopdar','Kopdar Python Contoh','Contoh baris acara', '2027-01-16 14:00+07','2027-01-16 17:00+07','in_person','beginner','Kota Contoh',now()
FROM chapter WHERE slug='kota-contoh'
ON CONFLICT (slug) DO NOTHING;
-- A proposed event stays unpublished, with no date and no RSVP.
INSERT INTO event (slug,title,summary,format,audience_level,city)
VALUES ('demo-usulan','Usulan Pertemuan Contoh','Usulan, belum dikonfirmasi','in_person','beginner','Kota Contoh')
ON CONFLICT (slug) DO NOTHING;
INSERT INTO archive_entry (slug,category,title,summary,original_date,published_at)
VALUES ('demo-arsip-2017','event_announcement','Pengumuman Pertemuan Contoh','Pengumuman fiktif untuk demonstrasi arsip','2017-11-07',now())
ON CONFLICT (slug) DO NOTHING;
INSERT INTO source_record (platform,external_id,canonical_url,archive_entry_id)
SELECT 'blogger','demo-demo-arsip-2017','https://example.org/contoh/pengumuman-lama.html',id
FROM archive_entry WHERE slug='demo-arsip-2017'
ON CONFLICT (platform,external_id) DO NOTHING;
INSERT INTO legacy_redirect (old_path,archive_entry_id)
SELECT '/contoh/pengumuman-lama.html',id
FROM archive_entry WHERE slug='demo-arsip-2017'
ON CONFLICT (old_path) DO NOTHING;
COMMIT;

-- Upcoming published events, relative to a fixed demo timestamp.
SELECT title, city, starts_at AT TIME ZONE timezone AS local_start
FROM python_id.event
WHERE published_at <= now() AND status='scheduled'
  AND starts_at >= TIMESTAMPTZ '2027-01-01 00:00+07'
ORDER BY starts_at;
