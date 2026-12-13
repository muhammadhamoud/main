"""Shared context of every page: site settings, menus, language links, canonical URL, SEO override."""
from django.conf import settings
from django.urls import translate_url
from django.utils import translation

from . import nav
from .models import Page, SeoOverride, SiteSettings


def strip_language(path):
    """'/ar/platform/' -> '/platform/' (the path SEO overrides and hreflang work with)."""
    for code, _name in settings.LANGUAGES:
        if code != settings.LANGUAGE_CODE and (path == f'/{code}/' or path.startswith(f'/{code}/')):
            return path[len(code) + 1:] or '/'
    return path


def tracking(s):
    """Analytics ids and search-engine codes: .env first, then Site settings. ANALYTICS_ON = the consent banner shows."""
    ga4, clarity = settings.GA4_MEASUREMENT_ID, settings.CLARITY_PROJECT_ID
    return {
        'GA4_ID': ga4,
        'CLARITY_ID': clarity,
        'ANALYTICS_ON': bool(ga4 or clarity),
        'CONSENT_DAYS': settings.ANALYTICS_CONSENT_DAYS,
        'GOOGLE_VERIFY': settings.SEARCH_CONSOLE_VERIFICATION or s.google_site_verification,
        'BING_VERIFY': settings.BING_VERIFICATION or s.bing_site_verification,
        'PLAUSIBLE_DOMAIN': settings.PLAUSIBLE_DOMAIN or s.plausible_domain,
    }


def site(request):
    lang = translation.get_language() or settings.LANGUAGE_CODE
    path = request.path
    s = SiteSettings.load()
    bare = strip_language(path)
    languages = []
    for code, _name in settings.LANGUAGES:
        url = translate_url(path, code)
        languages.append({'code': code, 'name': settings.LANGUAGE_NATIVE[code], 'url': url,
                          'absolute': settings.SITE_URL + url, 'current': code == lang})
    return {
        'site': s,
        'SITE_URL': settings.SITE_URL,
        'APP_URL': settings.APP_URL,
        'APP_SIGNIN_URL': settings.APP_SIGNIN_URL,
        'TURNSTILE_SITE_KEY': settings.TURNSTILE_SITE_KEY if settings.TURNSTILE_SECRET_KEY else '',
        **tracking(s),
        'LANG': lang,
        'IS_RTL': lang in settings.RTL_LANGUAGES,
        'languages': languages,
        'canonical_url': settings.SITE_URL + path,
        'bare_path': bare,
        'seo_override': SeoOverride.find(bare, lang),
        'menus': nav.menus(),
        'footer_pages': Page.footer_pages(lang),
        'announcement': s.announcement(lang),
    }
