from .base import *  # noqa: F401,F403
from .base import env_bool

DEBUG = env_bool('DEBUG', True)
ALLOWED_HOSTS = ['*']
SERVE_MEDIA = True
# Plain static storage in development: no collectstatic needed, CSS edits show at once.
STORAGES['staticfiles'] = {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}  # noqa: F405
