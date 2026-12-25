"""Files for crawlers and AI assistants: robots.txt, llms.txt / llms-full.txt (https://llmstxt.org), security.txt,
the web manifest, and a health check for the server's monitoring."""
import json

from django.conf import settings
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.template.loader import render_to_string
from django.templatetags.static import static
from django.utils import timezone, translation
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET

from apps.blog.models import Post

from .models import Page, SiteSettings

# Search engines and the AI assistants' search and answer crawlers are welcome: being cited by ChatGPT, Claude,
# Perplexity, Gemini and Copilot is part of the plan. Admin and form endpoints are not for crawling.
AI_AGENTS = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot',
             'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot-Extended', 'Bingbot', 'CCBot']


def _text(body):
    return HttpResponse(body, content_type='text/plain; charset=utf-8')


@require_GET
@cache_control(public=True, max_age=3600)
def robots_txt(request):
    rules = ['Allow: /', f'Disallow: /{settings.ADMIN_PATH}', 'Disallow: /thanks/', 'Disallow: /*/thanks/', '']
    lines = ['# ROInsight: search engines and AI assistants are welcome.', '', 'User-agent: *', *rules]
    lines += [f'User-agent: {agent}' for agent in AI_AGENTS] + rules
    lines += [f'Sitemap: {settings.SITE_URL}/sitemap.xml', f'# AI summary: {settings.SITE_URL}/llms.txt', '']
    return _text('\n'.join(lines))


def _facts():
    from . import analyses, catalog, copy
    return {'analyses': analyses.ANALYSES, 'features': copy.FEATURES, 'solutions': copy.SOLUTIONS, 'areas': catalog.areas(),
            'report_count': catalog.report_count(), 'datasets': copy.DATASETS, 'not_collected': copy.NOT_COLLECTED}


@require_GET
@cache_control(public=True, max_age=3600)
def llms_txt(request):
    with translation.override('en'):
        body = render_to_string('seo/llms.txt', {
            'SITE_URL': settings.SITE_URL, 'APP_URL': settings.APP_URL, 'site': SiteSettings.load(),
            'posts': Post.published().filter(language='en', noindex=False)[:50],
            'pages': Page.objects.filter(is_published=True, language='en'),
            **_facts(),
        })
    return _text(body)


@require_GET
@cache_control(public=True, max_age=3600)
def llms_full_txt(request):
    """The site's facts and every English post in full Markdown, for assistants that read one file."""
    site = SiteSettings.load()
    pages = list(Page.objects.filter(is_published=True, language='en'))
    for p in pages:
        p.body = Page.fill_company(p.body, site, html=False)
    with translation.override('en'):
        body = render_to_string('seo/llms-full.txt', {
            'SITE_URL': settings.SITE_URL, 'APP_URL': settings.APP_URL, 'site': site,
            'posts': Post.published().filter(language='en', noindex=False),
            'pages': pages,
            **_facts(),
        })
    return _text(body)


@require_GET
def security_txt(request):
    s = SiteSettings.load()
    expires = (timezone.now() + timezone.timedelta(days=365)).strftime('%Y-%m-%dT00:00:00Z')
    return _text(f'Contact: mailto:{s.contact_email}\nExpires: {expires}\nPreferred-Languages: en, ar, fr\n'
                 f'Canonical: {settings.SITE_URL}/.well-known/security.txt\n')


@require_GET
@cache_control(public=True, max_age=86400)
def webmanifest(request):
    icons = [{'src': static(f'img/icons/{name}.png'), 'sizes': size, 'type': 'image/png', 'purpose': purpose}
             for name, size, purpose in (('icon-192', '192x192', 'any'), ('icon-512', '512x512', 'any'),
                                         ('icon-maskable-512', '512x512', 'maskable'))]
    data = {'name': 'ROInsight', 'short_name': 'ROInsight', 'start_url': '/', 'display': 'browser',
            'background_color': '#F6F4EF', 'theme_color': '#01579B', 'icons': icons}
    return HttpResponse(json.dumps(data), content_type='application/manifest+json')


@require_GET
def healthz(request):
    with connection.cursor() as cur:
        cur.execute('SELECT 1')
    return JsonResponse({'ok': True})


def retired_language(request, rest=None):
    """/fr/<path> -> /<path> (301) while French is switched off."""
    from django.http import HttpResponsePermanentRedirect
    query = request.META.get('QUERY_STRING', '')
    return HttpResponsePermanentRedirect('/' + (rest or '') + ('?' + query if query else ''))
