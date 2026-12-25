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

from . import analyses, catalog, copy, guides
from .models import CustomerLogo, Faq, Office, Page, Partner, Plan, SiteSettings, TeamMember, Testimonial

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


def _open_jobs():
    from apps.careers.models import JobOpening
    return JobOpening.open_roles().count()


def _catalog():
    return {'areas': catalog.areas(), 'teams': catalog.TEAMS, 'report_count': catalog.report_count()}


@require_GET
@public
def home(request):
    return render_page(
        request, 'pages/home.html',
        title=_('Hospitality BI and revenue intelligence on any PMS'),
        description=_('Hotel, restaurant and finance data in one place: a daily dashboard, 143 BI '
                      'reports and AI forecasting, for one property or a portfolio. Live in one day.'),
        faq_page='home', is_home=True,
        posts=Post.listed()[:3],
        testimonials=Testimonial.current()[:3],
        logos=list(CustomerLogo.objects.filter(is_active=True)),
        one_day=copy.ONE_DAY,
        new_features=[f for f in copy.FEATURES if f['slug'] in ('presentations', 'meetings', 'strategy')],
        showcase=[analyses.find(s) for s in ('booking-pace-pickup', 'groups-blocks', 'events-catering', 'cancellations',
                                             'ancillary-packages', 'guest-insights')],
        **_catalog(),
    )


@require_GET
@public
def platform(request):
    return render_page(
        request, 'pages/platform.html',
        title=_('Hotel BI platform: dashboard, reports and AI forecast'),
        description=_('One platform for hospitality data: performance dashboard, business intelligence reporting, AI '
                      'forecasting, code mappings, data health and access by property.'),
        faq_page='platform', crumbs=[(_('Platform'), None)], features=copy.FEATURES, also=copy.ALSO,
    )


@require_GET
@public
def ai(request):
    return render_page(
        request, 'pages/ai.html',
        title=_('AI for hotels: ask your data, get answers with figures'),
        description=_('Ask about your hotels in plain words. The AI Agent reads your checked data through safe tools and answers '
                      'with figures, tables and charts.'),
        faq_page='ai', crumbs=[(_('AI'), None)], ai=copy.AI,
        related=[f for f in copy.FEATURES if f['slug'] in ('insights', 'presentations', 'meetings', 'strategy')],
    )


@require_GET
@public
def analysis_list(request):
    return render_page(
        request, 'pages/analyses.html',
        title=_('Hotel analysis: pace, groups, events, cancellations and more'),
        description=_('Eleven ready analyses for hotels: executive overview, booking pace, mix, channels, accounts, guests, '
                      'rooms, groups, events, cancellations and ancillary revenue, with worked examples.'),
        faq_page='analysis', crumbs=[(_('Analysis'), None)], groups=analyses.by_group(),
        featured=analyses.find('groups-blocks'),
    )


@require_GET
@public
def analysis_detail(request, slug):
    """One analysis. Like the report guides, the body is in English: under /ar/ the page keeps the site's navigation
    in Arabic, shows the analysis in English, and points its canonical URL at the English page."""
    a = analyses.find(slug)
    if a is None:
        raise Http404
    english = (translation.get_language() or 'en').split('-')[0] == 'en'
    with translation.override('en'):
        canonical = settings.SITE_URL + reverse('web:analysis', args=[slug])
    return render_page(
        request, 'pages/analysis.html', title=a['title'], description=a['description'],
        crumbs=[(_('Analysis'), 'web:analyses'), (a['label'], None)],
        extra_faqs=[_Faq(q, ans) for q, ans in a['faqs']],
        a=a, in_plans=analyses.plans_for(a), related=[analyses.find(r) for r in a['related']],
        english=english, canonical_url=canonical, content_langs=['en'],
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
        f=f, others=others, questions=copy.INSIGHT_QUESTIONS, **_catalog(),
    )


@require_GET
@public
def reports(request):
    return render_page(
        request, 'pages/reports.html',
        title=_('143 hotel reports: revenue, pace, forecast and more'),
        description=_('Browse 143 hotel reports in 27 areas: performance, pace and pickup, forecast, mix, distribution, '
                      'owners, groups, F&B and more, each with a guide.'),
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
        title=_('%(area)s reports for hotels') % {'area': area['name']},
        description=_area_description(area),
        crumbs=[(_('Reports'), 'web:reports'), (area['name'], None)],
        area=area, related=related, extra_faqs=faqs, **_catalog(),
    )


def _area_description(area):
    """The area's text plus its report count, when both fit in a search result (about 160 characters)."""
    text = '%s %s' % (area['description'], _('%(count)s reports, each with a full guide.') % {'count': len(area['reports'])})
    return text if len(text) <= 160 else str(area['description'])


def _guide_title(name):
    """The longest wording that keeps the page title under about 60 characters."""
    for pattern in (_('%(report)s report for hotels: how to read it'), _('%(report)s report: how to read it'),
                    _('%(report)s report for hotels')):
        title = pattern % {'report': name}
        if len(title) <= 60:
            return title
    return _('%(report)s report') % {'report': name}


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
        title=_guide_title(r['name']), description=page['summary'],
        crumbs=[(_('Reports'), 'web:reports'), (a['name'], ('web:report_area', a['slug'])), (r['name'], None)],
        extra_faqs=faqs, source_text=source, english=english, canonical_url=canonical, content_langs=['en'], **page,
    )


@require_GET
@public
def solutions(request):
    return render_page(
        request, 'pages/solutions.html',
        title=_('Reporting for hotels, groups, owners and restaurants'),
        description=_('How hotels, hotel groups, owners and restaurants use ROInsight to read performance, compare '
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
        title=_('Hotel data integrations: any PMS, POS and ERP'),
        description=_('ROInsight connects to any hotel PMS, restaurant POS, finance and payroll systems, benchmark data '
                      'and Excel. Read-only, connected in one day.'),
        faq_page='integrations', crumbs=[(_('Integrations'), None)],
        integrations=copy.INTEGRATIONS, one_day=copy.ONE_DAY,
    )


@require_GET
@public
def pricing(request):
    plans = list(Plan.objects.filter(is_active=True))
    return render_page(
        request, 'pages/pricing.html',
        title=_('Pricing: plans for hotels, groups and owners'),
        description=_('Four plans, from one hotel to a portfolio: everyday analysis, commercial depth, AI and '
                      'specialist analysis. Add any analysis to any plan. 30-day money-back guarantee.'),
        faq_page='pricing', crumbs=[(_('Pricing'), None)],
        plans=plans, points=copy.PRICING_POINTS, matrix=copy.plan_matrix(plans),
    )


@require_GET
@public
def data_collected(request):
    return render_page(
        request, 'pages/data.html',
        title=_('What hotel data we collect (no guest PII)'),
        description=_('Exactly what hotel data ROInsight collects: reservations, stays, packages, blocks and codes. No '
                      'guest names, e-mails, phone numbers or card details.'),
        faq_page='data', crumbs=[(_('Data we collect'), None)],
        datasets=copy.DATASETS, not_collected=copy.NOT_COLLECTED, dimensions=copy.DIMENSIONS, measures=copy.MEASURES,
    )


@require_GET
@public
def about(request):
    return render_page(
        request, 'pages/about.html',
        title=_('About us: a hospitality data company'),
        description=_('ROInsight is a hospitality data company. We give hotels, groups and owners a commercial setup '
                      'that works from day one: clean data, standard codes, ready reports and a forecast.'),
        faq_page='about', crumbs=[(_('About'), None)], promises=copy.PROMISES, features=copy.FEATURES,
        team=list(TeamMember.objects.filter(is_active=True)), offices=Office.active(),
        partner_groups=Partner.groups(), open_jobs=_open_jobs(),
    )


@require_GET
@public
def security(request):
    return render_page(
        request, 'pages/security.html',
        title=_('Security: read-only, encrypted, access by property'),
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
    # Only the languages the page is written in are alternates; a fallback (English text under /ar/) points its
    # canonical URL at the version it shows, so search engines don't see three copies of one text.
    langs = list(Page.objects.filter(slug=slug, is_published=True).values_list('language', flat=True))
    extra = {'content_langs': langs}
    if obj.language != translation.get_language():
        with translation.override(obj.language):
            extra['canonical_url'] = settings.SITE_URL + reverse('web:page', args=[slug])
    return render_page(request, 'pages/markdown_page.html', title=obj.title, description=obj.description,
                       crumbs=[(obj.title, None)], obj=obj, body_html=obj.html_with_company(SiteSettings.load()), **extra)


def page_not_found(request, exception=None):
    return render_page(request, 'errors/404.html', title=_('Page not found'), description='', status=404, noindex=True)


def server_error(request):
    # No context processors here: the database may be the reason for the error.
    from django.template import loader
    from django.http import HttpResponseServerError
    return HttpResponseServerError(loader.get_template('errors/500.html').render())
