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
