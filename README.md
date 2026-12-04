# Python Indonesia · Django starter

[DESIGN.md](DESIGN.md) records the shared visual tokens and UI conventions.
With npm available, validate it using Google's CLI.

```sh
npx -p @google/design.md designmd lint DESIGN.md
```

## Run locally

The Django version uses templates and normal GET form submissions for
shareable URLs e.g. `/acara/?kota=Kota+Contoh&format=in_person` and
`/arsip/?tahun=2017`. Its core public pages work without JavaScript.
Editors can manage the catalog in Django admin. No SPA, account sign-up,
public submission form, or built-in RSVP. The admin's date-entry timezone in
this local configuration is WIB; event displays can use each event's IANA
timezone. In the local fixture, chapter verification is simulated only.

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run
these commands from the repository root. uv creates the project virtual
environment and installs the dependencies declared in `pyproject.toml`.

```sh
uv sync
uv run python django/manage.py migrate
uv run python django/manage.py seed_demo
uv run python django/manage.py createsuperuser    # optional if you want /admin/
uv run python django/manage.py runserver
```

Open http://127.0.0.1:8000/. Demo events with a date in the past move to the
Lampau filter automatically. The sample draft is in admin but returns 404
publicly.

Run the Django tests and Ruff checks from the repository root.

```sh
uv run --directory django python manage.py test
uv run ruff check
uv run ruff format --check
```

Use `uv run ruff format` to apply formatting. The initial `uv sync` generates
`uv.lock`. Commit it to share the resolved dependencies, then use
`uv sync --locked` to reproduce the environment.

SQLite is the out-of-the-box local default. To use PostgreSQL, create a database
and minimally privileged owner for the app, then export `POSTGRES_DB`,
`POSTGRES_USER`, `POSTGRES_PASSWORD`, and optionally `POSTGRES_HOST` and
`POSTGRES_PORT` before running Django migrations. **Do not apply the standalone
SQL example to provision the Django app.** Django models and their included
migration are the source of truth for Django.

## Before public launch

Build a reviewed, dry-run-able import command for the migration ZIP. Import
source provenance first, stage records as drafts, verify links and chapter
contacts, and compare the old URL map before cutover. The earlier archive's
missing Meetup records are not reconstructed here. Add a maintained Code of
Conduct and reporting channel. Configure production settings (secrets, HTTPS,
hostnames, static files, backups and logs) before publishing. Rotate/replace
local-only settings; never expose Django's development server as production.

## Why Django for the public site?

Django gives volunteers conventional Python and server-rendered templates,
admin for internal edits, migration commands, and precise control of old URLs.

- Django admin: https://docs.djangoproject.com/en/5.2/ref/contrib/admin/
- Django migrations: https://docs.djangoproject.com/en/5.2/topics/migrations/

## Local seed data

Django’s default seed data lives in
[`sample.json`](django/catalog/management/commands/sample.json). The original SQL, Django fixture, HTML fixture, and generated HTML are
stored in the Git-ignored `.config/` directory.

To load the private Django fixture into a separate local database that has
already been migrated, pass its path explicitly. The private fixture includes
the historical redirect used by the original seed.

```sh
uv run python django/manage.py seed_demo --data-file .config/django/seed.json
```

The seed commands add missing rows. Use a fresh local database to preview the
fictional catalog without rows from an earlier seed.

See the [offline prototype](extras/README.md), [Kubernetes deployment guide](k8s/README.md), and [PostgreSQL sample database README](k8s/database/README.md).
