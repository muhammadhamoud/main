from django.http import Http404
from django.shortcuts import render
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET

from apps.blog.models import Post

from . import catalog, copy
from .models import CustomerLogo, Faq, Page, Testimonial

public = cache_control(public=True, max_age=300)


def _url(target):
    """Breadcrumb target: None (the current page), a URL name, or (URL name, argument)."""
    if not target:
        return None
    return reverse(target[0], args=[target[1]]) if isinstance(target, tuple) else reverse(target)


def render_page(request, template, *, title, description, faq_page=None, crumbs=None, status=200, **ctx):
    """Every public page: its title and description (the SEO override in the admin wins), breadcrumbs and FAQs."""
    faqs = Faq.for_page(faq_page) if faq_page else []
    resolved = [(name, _url(target)) for name, target in (crumbs or [])]
    ctx.update({'page_title': title, 'page_description': description, 'faqs': faqs, 'crumbs': resolved})
    return render(request, template, ctx, status=status)


def _catalog():
    return {'areas': catalog.areas(), 'teams': catalog.TEAMS, 'report_count': catalog.report_count()}


@require_GET
@public
def home(request):
    return render_page(
        request, 'pages/home.html',
        title=_('Revenue intelligence for hotels, on any PMS'),
        description=_('Zyenth turns the daily extract from your PMS into dashboards, forecasts and Power BI reports '
                      'for one hotel or a whole portfolio. Read-only, no PMS changes.'),
        faq_page='home', is_home=True,
        posts=Post.listed()[:3],
        testimonials=Testimonial.current()[:3],
        logos=list(CustomerLogo.objects.filter(is_active=True)),
        **_catalog(),
    )


@require_GET
@public
def platform(request):
    return render_page(
        request, 'pages/platform.html',
        title=_('The platform'),
        description=_('Dashboard, Power BI reports, budget and forecast, code mappings, data health and access '
                      'control: everything Zyenth does with your PMS data.'),
        faq_page='platform', crumbs=[(_('Platform'), None)], sections=copy.PLATFORM, also=copy.ALSO,
    )


@require_GET
@public
def reports(request):
    return render_page(
        request, 'pages/reports.html',
        title=_('Reports'),
        description=_('See the reports: performance dashboard, stay performance, booking behaviour, mix and sources, '
                      'and reservation detail, refreshed from your PMS every day.'),
        crumbs=[(_('Reports'), None)], reports=copy.REPORTS,
        **_catalog(),
    )


@require_GET
@public
def solutions(request):
    return render_page(
        request, 'pages/solutions.html',
        title=_('Solutions for hotels, groups and owners'),
        description=_('How hotels, hotel groups and owners use Zyenth to read performance, compare properties like '
                      'for like and plan budgets.'),
        crumbs=[(_('Solutions'), None)], solutions=copy.SOLUTIONS,
    )


@require_GET
@public
def security(request):
    return render_page(
        request, 'pages/security.html',
        title=_('Security'),
        description=_('Read-only collection from your PMS, encrypted transfer, access by role and property, and a full '
                      'record of who opened what.'),
        faq_page='security', crumbs=[(_('Security'), None)],
    )


@require_GET
@public
def page(request, slug):
    obj = Page.get_for(slug, translation.get_language())
    if obj is None:
        raise Http404
    return render_page(request, 'pages/markdown_page.html', title=obj.title, description=obj.description,
                       crumbs=[(obj.title, None)], obj=obj)


def page_not_found(request, exception=None):
    return render_page(request, 'errors/404.html', title=_('Page not found'), description='', status=404, noindex=True)


def server_error(request):
    # No context processors here: the database may be the reason for the error.
    from django.template import loader
    from django.http import HttpResponseServerError
    return HttpResponseServerError(loader.get_template('errors/500.html').render())
