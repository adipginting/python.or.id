"""Production WSGI entrypoint. Uses settings_prod by default."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings_prod")

application = get_wsgi_application()
