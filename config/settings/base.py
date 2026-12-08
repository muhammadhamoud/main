"""Settings shared by every environment. Values come from .env (see .env.example); nothing secret lives here."""
import os
from pathlib import Path

from dotenv import load_dotenv
from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / '.env')


def env(name, default=''):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    return env(name, str(default)).strip().lower() in ('1', 'true', 'yes', 'on')


def env_list(name, default=''):
    return [v.strip() for v in env(name, default).split(',') if v.strip()]


SECRET_KEY = env('SECRET_KEY', 'dev-only-not-secret')
DEBUG = env_bool('DEBUG', False)
ALLOWED_HOSTS = env_list('ALLOWED_HOSTS', 'localhost,127.0.0.1')
CSRF_TRUSTED_ORIGINS = env_list('CSRF_TRUSTED_ORIGINS')

# Public addresses. SITE_URL builds canonical links, the sitemap and llms.txt; APP_URL is the client portal.
SITE_URL = env('SITE_URL', 'https://zyenth.com').rstrip('/')
APP_URL = env('APP_URL', 'https://app.zyenth.com').rstrip('/')
APP_SIGNIN_URL = env('APP_SIGNIN_URL', APP_URL + '/login')
ADMIN_PATH = env('ADMIN_PATH', 'manage').strip('/') + '/'

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sitemaps',
    'django.contrib.humanize',
    'apps.web',
    'apps.blog',
    'apps.leads',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.web.middleware.SecurityHeadersMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'],
    'APP_DIRS': True,
    'OPTIONS': {
        'context_processors': [
            'django.template.context_processors.request',
            'django.contrib.auth.context_processors.auth',
            'django.contrib.messages.context_processors.messages',
            'django.template.context_processors.i18n',
            'apps.web.context_processors.site',
        ],
    },
}]

# SQLite by default (a marketing site with a few writes a day); PostgreSQL by setting DB_ENGINE and DB_*.
DB_ENGINE = env('DB_ENGINE', 'django.db.backends.sqlite3')
if DB_ENGINE.endswith('sqlite3'):
    DATABASES = {'default': {'ENGINE': DB_ENGINE, 'NAME': env('DB_NAME', str(BASE_DIR / 'var' / 'site.sqlite3'))}}
else:
    DATABASES = {'default': {
        'ENGINE': DB_ENGINE, 'NAME': env('DB_NAME'), 'USER': env('DB_USER'), 'PASSWORD': env('DB_PASSWORD'),
        'HOST': env('DB_HOST', 'localhost'), 'PORT': env('DB_PORT', ''), 'CONN_MAX_AGE': 60,
    }}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CACHES = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache', 'LOCATION': 'zyenth-site'}}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 10}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
]

# Languages: English at the root, Arabic under /ar/, French under /fr/.
LANGUAGE_CODE = 'en'
LANGUAGES = [('en', _('English')), ('ar', _('Arabic')), ('fr', _('French'))]
LANGUAGE_NATIVE = {'en': 'English', 'ar': 'العربية', 'fr': 'Français'}
RTL_LANGUAGES = {'ar'}
LOCALE_PATHS = [BASE_DIR / 'locale']
USE_I18N = True
TIME_ZONE = env('TIME_ZONE', 'Asia/Dubai')
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = Path(env('STATIC_ROOT', str(BASE_DIR / 'staticfiles')))
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_URL = '/media/'
MEDIA_ROOT = Path(env('MEDIA_ROOT', str(BASE_DIR / 'media')))
SERVE_MEDIA = env_bool('SERVE_MEDIA', False)
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}
WHITENOISE_MAX_AGE = 60 * 60 * 24 * 365

# E-mail: new leads are sent to LEADS_NOTIFY (comma separated) and to the address in Site settings.
EMAIL_BACKEND = env('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = env('EMAIL_HOST', '')
EMAIL_PORT = int(env('EMAIL_PORT', '587') or 587)
EMAIL_HOST_USER = env('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = env('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = env_bool('EMAIL_USE_TLS', True)
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', 'Zyenth <no-reply@zyenth.com>')
LEADS_NOTIFY = env_list('LEADS_NOTIFY')
LEADS_RATE_LIMIT = int(env('LEADS_RATE_LIMIT', '5') or 5)   # forms per IP per hour

# Where the Markdown content lives (blog posts and legal pages): `manage.py import_content` reads it.
CONTENT_DIR = BASE_DIR / 'content'

LOGGING = {
    'version': 1, 'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': env('LOG_LEVEL', 'WARNING')},
}
