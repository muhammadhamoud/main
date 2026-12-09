from django.conf import settings
from django.http import Http404
from django.shortcuts import render
from django.utils.html import escape
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET

from apps.blog.models import Post

from . import catalog, copy, guides
from .models import CustomerLogo, Faq, Page, Plan, Testimonial

public = cache_control(public=True, max_age=300)


def _url(target):
    """Breadcrumb target: None (the current page), a URL name, or (URL name, argument)."""
    if not target:
        return None
    return reverse(target[0], args=[target[1]]) if isinstance(target, tuple) else reverse(target)


def render_page(request, template, *, title, description, faq_page=None, crumbs=None, status=200, **ctx):
    """Every public page: its title and description (the SEO override in the admin wins), breadcrumbs and FAQs."""
    faqs = (Faq.for_page(faq_page) if faq_page else []) + list(ctx.pop('extra_faqs', []))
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
        title=_('Hospitality data and revenue intelligence, on any PMS'),
        description=_('Hotel, restaurant and finance data in one place: dashboards, AI forecasting and business '
                      'intelligence reports for one property or a whole portfolio. Connected in one day.'),
        faq_page='home', is_home=True,
        posts=Post.listed()[:3],
        testimonials=Testimonial.current()[:3],
        logos=list(CustomerLogo.objects.filter(is_active=True)),
        one_day=copy.ONE_DAY,
        **_catalog(),
    )


@require_GET
@public
def platform(request):
    return render_page(
        request, 'pages/platform.html',
        title=_('The platform'),
        description=_('One platform for hospitality data: performance dashboard, business intelligence reporting, AI '
                      'forecasting, code mappings, data health and access by property.'),
        faq_page='platform', crumbs=[(_('Platform'), None)], features=copy.FEATURES, also=copy.ALSO,
    )


def _find(items, slug):
    for it in items:
        if it['slug'] == slug:
            return it
    raise Http404


@require_GET
@public
def feature(request, slug):
    f = _find(copy.FEATURES, slug)
    others = [o for o in copy.FEATURES if o['slug'] != slug]
    return render_page(
        request, 'pages/feature.html', title=f['title'], description=f['description'],
        faq_page=f'platform-{slug}', crumbs=[(_('Platform'), 'web:platform'), (f['label'], None)],
        f=f, others=others, **_catalog(),
    )


@require_GET
@public
def reports(request):
    return render_page(
        request, 'pages/reports.html',
        title=_('Hotel reports catalogue'),
        description=_('Browse 143 hospitality reports in 27 areas: performance, pace and pickup, forecast, mix, '
                      'distribution, owners, groups, F&B and more. Search by what you need to know.'),
        faq_page='reports', crumbs=[(_('Reports'), None)], reports=copy.REPORTS,
        **_catalog(),
    )


class _Faq:
    """A question built from page content, shaped like apps.web.models.Faq for the FAQ block and JSON-LD."""
    def __init__(self, question, answer):
        self.question, self.answer, self.answer_html = str(question), str(answer), f'<p>{escape(answer)}</p>'


@require_GET
@public
def report_area(request, slug):
    areas = catalog.areas()
    area = _find(areas, slug)
    pvs = guides.previews(area)
    for r in area['reports']:
        r['pv'] = pvs[r['slug']]
    teams = set(area['teams'].split())
    related = [a for a in areas if a['slug'] != slug and teams & set(a['teams'].split())][:6]
    faqs = [_Faq(_('What does the %(report)s report show?') % {'report': r['name']}, r['description'])
            for r in area['reports'] if r['description']][:6]
    if area['source']:
        faqs.append(_Faq(_('What data do %(area)s reports need?') % {'area': area['name']},
                         _('Your daily PMS extract, plus a feed from your %(source)s.') % {'source': area['source']}))
    else:
        faqs.append(_Faq(_('What data do %(area)s reports need?') % {'area': area['name']},
                         _('Only your daily PMS extract and the budgets and forecasts kept in the platform.')))
    return render_page(
        request, 'pages/report_area.html',
        title=_('%(area)s reports') % {'area': area['name']}, description=str(area['description']),
        crumbs=[(_('Reports'), 'web:reports'), (area['name'], None)],
        area=area, related=related, extra_faqs=faqs, **_catalog(),
    )


@require_GET
@public
def report_guide(request, area, report):
    """One report's guide. The guides are written in English: under /ar/ and /fr/ the page keeps the site's navigation
    in that language, shows the guide in English, and points its canonical URL at the English page."""
    page = guides.find(area, report)
    if page is None:
        raise Http404
    a, r = page['area'], page['report']
    english = (translation.get_language() or 'en').split('-')[0] == 'en'
    source = (_('Your daily PMS extract, plus a feed from your %(source)s.') % {'source': a['source']} if a['source']
              else _('Only your daily PMS extract and the budgets and forecasts kept in the platform.'))
    faqs = [_Faq(_('What does the %(report)s report show?') % {'report': r['name']}, page['summary']),
            _Faq(_('Who uses the %(report)s report?') % {'report': r['name']}, ', '.join(page['guide']['who']) + '.'),
            _Faq(_('What data does the %(report)s report need?') % {'report': r['name']}, source)]
    with translation.override('en'):
        canonical = settings.SITE_URL + reverse('web:report_guide', args=[area, report])
    return render_page(
        request, 'pages/report_guide.html',
        title=_('%(report)s report: guide') % {'report': r['name']}, description=page['summary'],
        crumbs=[(_('Reports'), 'web:reports'), (a['name'], ('web:report_area', a['slug'])), (r['name'], None)],
        extra_faqs=faqs, source_text=source, english=english, canonical_url=canonical, **page,
    )


@require_GET
@public
def solutions(request):
    return render_page(
        request, 'pages/solutions.html',
        title=_('Solutions for hotels, groups, owners and restaurants'),
        description=_('How hotels, hotel groups, owners and restaurants use Zyenth to read performance, compare '
                      'properties like for like and plan ahead.'),
        faq_page='solutions', crumbs=[(_('Solutions'), None)], solutions=copy.SOLUTIONS,
    )


@require_GET
@public
def solution(request, slug):
    s = _find(copy.SOLUTIONS, slug)
    areas = {a['slug']: a for a in catalog.areas()}
    return render_page(
        request, 'pages/solution.html', title=s['title'], description=s['description'],
        faq_page=f'solutions-{slug}', crumbs=[(_('Solutions'), 'web:solutions'), (s['label'], None)],
        s=s, picked=[areas[k] for k in s['areas'] if k in areas],
        others=[o for o in copy.SOLUTIONS if o['slug'] != slug],
    )


@require_GET
@public
def integrations(request):
    return render_page(
        request, 'pages/integrations.html',
        title=_('Integrations: PMS, POS, finance and more'),
        description=_('Zyenth connects to any hotel PMS, restaurant POS, finance and payroll systems, benchmark data '
                      'and Excel. Read-only, connected in one day.'),
        faq_page='integrations', crumbs=[(_('Integrations'), None)],
        integrations=copy.INTEGRATIONS, one_day=copy.ONE_DAY,
    )


@require_GET
@public
def pricing(request):
    return render_page(
        request, 'pages/pricing.html',
        title=_('Pricing'),
        description=_('Simple plans for one property or a whole portfolio. Pay for what you need, add any report '
                      'area to any plan, with a 30-day money-back guarantee.'),
        faq_page='pricing', crumbs=[(_('Pricing'), None)],
        plans=list(Plan.objects.filter(is_active=True)), points=copy.PRICING_POINTS,
    )


@require_GET
@public
def data_collected(request):
    return render_page(
        request, 'pages/data.html',
        title=_('What data we collect'),
        description=_('Exactly what hotel data Zyenth collects: reservations, stays, packages, blocks and codes. No '
                      'guest names, e-mails, phone numbers or card details.'),
        faq_page='data', crumbs=[(_('Data we collect'), None)],
        datasets=copy.DATASETS, not_collected=copy.NOT_COLLECTED, dimensions=copy.DIMENSIONS, measures=copy.MEASURES,
    )


@require_GET
@public
def about(request):
    return render_page(
        request, 'pages/about.html',
        title=_('About Zyenth'),
        description=_('Zyenth is not here to compete with the big BI companies. We help you build the best commercial '
                      'setup, for one property or an enterprise. Built for what\'s next.'),
        faq_page='about', crumbs=[(_('About'), None)], promises=copy.PROMISES,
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
