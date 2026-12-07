FROM python:3.13-slim AS build
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN pip install --no-cache-dir uv && uv sync --locked --no-dev

COPY django ./django
# collectstatic needs a key but no DB; dummy key is build-only.
RUN DJANGO_SECRET_KEY=build-only \
    DJANGO_SETTINGS_MODULE=settings_prod \
    PYTHONPATH=/app/django \
    uv run --no-dev --no-sync python django/manage.py collectstatic --noinput

FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    VIRTUAL_ENV=/app/.venv \
    PATH="/app/.venv/bin:$PATH"
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
COPY --from=build /app/django /app/django
COPY --from=build /app/pyproject.toml /app/uv.lock ./

# Non-root, read-only filesystem compatible (needs /tmp writable at runtime).
RUN useradd -u 101 -r -s /usr/sbin/nologin app && \
    mkdir -p /app/django/staticfiles && chown -R 101:101 /app
USER 101:101
EXPOSE 8000
ENV DJANGO_SETTINGS_MODULE=settings_prod PYTHONPATH=/app/django
CMD ["gunicorn", "wsgi:application", "--chdir", "/app/django", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "30"]
