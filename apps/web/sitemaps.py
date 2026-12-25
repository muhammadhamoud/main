"""sitemap.xml: every page in every language, with hreflang alternates (Django's i18n sitemap)."""
from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.sitemaps import Sitemap as BaseSitemap
from django.urls import reverse

from apps.blog.models import Category, Post

from .models import Page


class Sitemap(BaseSitemap):
    """Always the public address (SITE_URL), never the host the request happened to use (proxy, IP, www)."""

    def get_domain(self, site=None):
        return urlsplit(settings.SITE_URL).netloc

    def get_protocol(self, protocol=None):
        return urlsplit(settings.SITE_URL).scheme or 'https'


class StaticSitemap(Sitemap):
    i18n = True
    alternates = True
    x_default = True
    changefreq = 'weekly'
    PRIORITY = {'web:home': 1.0, 'web:platform': 0.9, 'web:ai': 0.9, 'web:reports': 0.9, 'web:pricing': 0.9, 'web:analyses': 0.9, 'leads:demo': 0.8,
                'web:feature': 0.8, 'web:solution': 0.8, 'web:report_area': 0.7}

    def items(self):
        from . import catalog, copy
        names = ['web:home', 'web:platform', 'web:analyses', 'web:ai', 'web:reports', 'web:solutions', 'web:integrations', 'web:pricing',
                 'web:data', 'web:security', 'web:about', 'careers:list', 'leads:demo', 'leads:contact', 'blog:list']
        return ([(n, None) for n in names]
                + [('web:feature', f['slug']) for f in copy.FEATURES]
                + [('web:solution', s['slug']) for s in copy.SOLUTIONS]
                + [('web:report_area', g['slug']) for g in catalog.GROUPS])

    def location(self, item):
        name, arg = item
        return reverse(name, args=[arg] if arg else [])

    def priority(self, item):
        return self.PRIORITY.get(item[0], 0.6)


class PostSitemap(Sitemap):
    """One entry per post row: each language version is its own post (hreflang links them on the page)."""
    changefreq = 'monthly'
    priority = 0.7

    def items(self):
        return Post.published().filter(noindex=False, language__in=[c for c, _n in settings.LANGUAGES])

    def lastmod(self, obj):
        return obj.updated_at


class CategorySitemap(Sitemap):
    i18n = True
    alternates = True
    changefreq = 'weekly'
    priority = 0.4

    def items(self):
        # Only categories with posts: an empty category page is thin and is marked noindex.
        return list(Category.objects.filter(posts__in=Post.published().filter(noindex=False)).distinct())

    def location(self, obj):
        return reverse('blog:category', args=[obj.slug])


class PageSitemap(Sitemap):
    changefreq = 'yearly'
    priority = 0.2

    def items(self):
        return Page.objects.filter(is_published=True, language__in=[c for c, _n in settings.LANGUAGES])

    def lastmod(self, obj):
        return obj.updated_at


class GuideSitemap(Sitemap):
    """One guide per report. English only: the guides are written in English and the AR/FR pages point their canonical
    URL at the English page."""
    changefreq = 'monthly'
    priority = 0.6

    def items(self):
        from . import guides
        return guides.all_pages()

    def location(self, item):
        from django.utils import translation
        with translation.override('en'):
            return reverse('web:report_guide', args=list(item))


class AnalysisSitemap(Sitemap):
    """One page per analysis. English only, like the guides: the AR page points its canonical URL at the English page."""
    changefreq = 'monthly'
    priority = 0.8

    def items(self):
        from . import analyses
        return [a['slug'] for a in analyses.ANALYSES]

    def location(self, item):
        from django.utils import translation
        with translation.override('en'):
            return reverse('web:analysis', args=[item])


class JobSitemap(Sitemap):
    """Open roles, in every language (the role text falls back to English where no translation was entered)."""
    i18n = True
    alternates = True
    changefreq = 'weekly'
    priority = 0.5

    def items(self):
        from apps.careers.models import JobOpening
        return list(JobOpening.open_roles())

    def location(self, obj):
        return reverse('careers:job', args=[obj.slug])

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {'pages': StaticSitemap, 'analysis': AnalysisSitemap, 'guides': GuideSitemap, 'blog': PostSitemap, 'categories': CategorySitemap, 'legal': PageSitemap, 'jobs': JobSitemap}
