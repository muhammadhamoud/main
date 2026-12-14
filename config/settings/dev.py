from .base import *  # noqa: F401,F403
from .base import env_bool

DEBUG = env_bool('DEBUG', True)
ALLOWED_HOSTS = ['*']
SERVE_MEDIA = True
# Plain static storage in development: no collectstatic needed, CSS edits show at once.
STORAGES['staticfiles'] = {'BACKEND': 'apps.web.storage.DevStaticStorage'}  # noqa: F405  (?v=mtime, see apps/web/storage.py)
WHITENOISE_MAX_AGE = 0  # never let the browser keep an old file in development
# Serve static/ directly even with DEBUG=False (WhiteNoise follows DEBUG by default, and then only serves
# STATIC_ROOT, which locally is empty or a server path). Lets you try DEBUG=False without collectstatic.
WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True
