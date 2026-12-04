-- Python ID | PostgreSQL example. Run in a disposable database.
-- These are illustrative tables, not a Django migration.
BEGIN;
CREATE SCHEMA python_id;
SET LOCAL search_path = python_id, public;

CREATE TABLE chapter (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 slug text NOT NULL UNIQUE CHECK (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
 name text NOT NULL,
 city text NOT NULL,
 province text NOT NULL,
 website_url text CHECK (website_url ~ '^https://'),
 verified_at timestamptz
);
CREATE TABLE event (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 chapter_id bigint REFERENCES chapter(id) ON DELETE SET NULL,
 slug text NOT NULL UNIQUE CHECK (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
 title text NOT NULL,
 summary text NOT NULL,
 starts_at timestamptz,
 ends_at timestamptz,
 timezone text NOT NULL DEFAULT 'Asia/Jakarta',
 format text NOT NULL CHECK (format IN ('in_person','online','hybrid')),
 audience_level text NOT NULL DEFAULT 'all' CHECK (audience_level IN ('beginner','intermediate','all')),
 city text,
 venue text,
 rsvp_url text CHECK (rsvp_url ~ '^https://'),
 status text NOT NULL DEFAULT 'scheduled' CHECK (status IN ('scheduled','cancelled','postponed')),
 published_at timestamptz,
 CHECK (ends_at IS NULL OR (starts_at IS NOT NULL AND ends_at > starts_at)),
 CHECK (published_at IS NULL OR starts_at IS NOT NULL OR status IN ('postponed','cancelled'))
);
CREATE INDEX event_public_start ON event (starts_at, chapter_id) WHERE published_at IS NOT NULL;
CREATE TABLE archive_entry (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 event_id bigint REFERENCES event(id) ON DELETE SET NULL,
 slug text NOT NULL UNIQUE CHECK (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
 category text NOT NULL CHECK (category IN ('article','community_news','event_announcement','event_recap','event_materials','job','resource','site_page')),
 title text NOT NULL,
 summary text NOT NULL,
 body_markdown text NOT NULL DEFAULT '',
 original_date date,
 published_at timestamptz
);
CREATE INDEX archive_public_date ON archive_entry (original_date DESC NULLS LAST, id) WHERE published_at IS NOT NULL;
CREATE TABLE source_record (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 platform text NOT NULL CHECK (platform IN ('blogger','meetup','luma','other')),
 external_id text NOT NULL,
 canonical_url text NOT NULL UNIQUE CHECK (canonical_url ~ '^https://'),
 fetched_at timestamptz NOT NULL DEFAULT now(),
 event_id bigint REFERENCES event(id) ON DELETE CASCADE,
 archive_entry_id bigint REFERENCES archive_entry(id) ON DELETE CASCADE,
 CHECK (num_nonnulls(event_id, archive_entry_id) = 1),
 UNIQUE (platform, external_id)
);
CREATE TABLE legacy_redirect (
 old_path text PRIMARY KEY CHECK (old_path LIKE '/%' AND old_path NOT LIKE '//%' AND old_path !~ '[?#]'),
 event_id bigint REFERENCES event(id) ON DELETE CASCADE,
 archive_entry_id bigint REFERENCES archive_entry(id) ON DELETE CASCADE,
 CHECK (num_nonnulls(event_id, archive_entry_id) = 1)
);
CREATE TABLE event_resource (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 event_id bigint NOT NULL REFERENCES event(id) ON DELETE CASCADE,
 label text NOT NULL,
 kind text NOT NULL CHECK (kind IN ('slides','video','code','notes','other')),
 url text NOT NULL CHECK (url ~ '^https://'),
 UNIQUE (event_id, url)
);
COMMIT;

