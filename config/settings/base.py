"""Settings shared by every environment. Values come from .env (see .env.example); nothing secret lives here."""
import os
import sys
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
SITE_URL = env('SITE_URL', 'https://roinsight.com').rstrip('/')
APP_URL = env('APP_URL', 'https://app.roinsight.com').rstrip('/')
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
    'apps.careers',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    # Compress HTML, XML and text answers (waitress and Passenger don't); static files come pre-compressed from
    # WhiteNoise above. Django masks the CSRF token on every response, which covers the BREACH risk for forms.
    'django.middleware.gzip.GZipMiddleware',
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
    if 'mysql' in DB_ENGINE:
        # utf8mb4 so Arabic is stored as typed; strict mode so bad text fails loudly instead of becoming "????".
        # A database created as latin1 must be converted once: python manage.py mysql_utf8mb4 --apply.
        DATABASES['default']['OPTIONS'] = {'charset': 'utf8mb4', 'init_command': "SET sql_mode='STRICT_TRANS_TABLES'"}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CACHES = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache', 'LOCATION': 'roinsight-site'}}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 10}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
]

# Languages: English at the root, Arabic under /ar/. French is switched off for now (2026-12-09): its translations
# (locale/fr) and content (content/*/fr) are kept. To bring it back, add ('fr', _('French')) here and 'fr' to LANGS in
# scripts/i18n.py, fill the missing strings, and remove the /fr/ redirect in config/urls.py.
LANGUAGE_CODE = 'en'
LANGUAGES = [('en', _('English')), ('ar', _('Arabic'))]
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
# Job applicants' résumés: kept outside MEDIA_ROOT so they are never public; staff download them from the admin.
PRIVATE_MEDIA_ROOT = Path(env('PRIVATE_MEDIA_ROOT', str(BASE_DIR / 'var' / 'private')))
CAREERS_MAX_RESUME_MB = 5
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
# Port 587: EMAIL_USE_TLS=True (STARTTLS). Port 465: EMAIL_USE_SSL=True and EMAIL_USE_TLS=False. Never both.
EMAIL_USE_SSL = env_bool('EMAIL_USE_SSL', False)
EMAIL_USE_TLS = env_bool('EMAIL_USE_TLS', not EMAIL_USE_SSL) and not EMAIL_USE_SSL
EMAIL_TIMEOUT = int(env('EMAIL_TIMEOUT', '20') or 20)   # seconds; without it a stuck mail server holds the connection open
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', 'ROInsight <support@roinsight.com>')
LEADS_NOTIFY = env_list('LEADS_NOTIFY')
LEADS_RATE_LIMIT = int(env('LEADS_RATE_LIMIT', '5') or 5)   # forms per IP per hour
# The notification e-mail after a form is sent in a thread, so the visitor's page does not wait for the mail server
# (apps/leads/background.py). Off under `manage.py test`, so tests see the e-mail at once.
LEADS_MAIL_IN_BACKGROUND = env_bool('LEADS_MAIL_IN_BACKGROUND', sys.argv[1:2] != ['test'])
# Cloudflare Turnstile on the demo, contact and job application forms. Both keys empty = off (development, tests).
# Keys: Cloudflare dashboard > Turnstile (marketing/accounts/cloudflare_turnstile.md).
TURNSTILE_SITE_KEY = env('TURNSTILE_SITE_KEY', '').strip()
TURNSTILE_SECRET_KEY = env('TURNSTILE_SECRET_KEY', '').strip()

# Analytics and search engines (same variable names as marketing/.env). Each one empty = left out of the page.
# GA4 and Clarity load only after the visitor accepts analytics cookies in the banner (which appears only when one
# of them is set). The verification codes and Plausible domain win over the values in Site settings when set here.
GA4_MEASUREMENT_ID = env('GA4_MEASUREMENT_ID', '').strip()      # G-XXXXXXXXXX
CLARITY_PROJECT_ID = env('CLARITY_PROJECT_ID', '').strip()
SEARCH_CONSOLE_VERIFICATION = env('SEARCH_CONSOLE_VERIFICATION', '').strip()   # content="..." of the HTML tag
BING_VERIFICATION = env('BING_VERIFICATION', '').strip()
PLAUSIBLE_DOMAIN = env('PLAUSIBLE_DOMAIN', '').strip()
ANALYTICS_CONSENT_DAYS = int(env('ANALYTICS_CONSENT_DAYS', '365') or 365)   # ask again after this

# Where the Markdown content lives (blog posts and legal pages): `manage.py import_content` reads it.
CONTENT_DIR = BASE_DIR / 'content'

LOGGING = {
    'version': 1, 'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': env('LOG_LEVEL', 'WARNING')},
}
