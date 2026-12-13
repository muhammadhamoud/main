import logging

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache

from apps.web.models import Office, SiteSettings
from apps.web.views import render_page

from . import turnstile
from .forms import ContactForm, DemoForm
from .models import Lead

log = logging.getLogger(__name__)


def robot_error():
    return _('We could not confirm that you are a person. Please send the form again, or e-mail us.')


def _ip(request):
    fwd = request.META.get('HTTP_X_FORWARDED_FOR', '')
    return (fwd.split(',')[0].strip() if fwd else request.META.get('REMOTE_ADDR')) or None


def _over_limit(ip):
    key = f'leads:rate:{ip}'
    count = cache.get(key, 0)
    if count >= settings.LEADS_RATE_LIMIT:
        return True
    cache.set(key, count + 1, 3600)
    return False


def _notify(lead):
    s = SiteSettings.load()
    to = list(dict.fromkeys([*settings.LEADS_NOTIFY, s.sales_email]))
    lines = [f'{lead.get_kind_display()} from {lead.name} <{lead.email}>', '']
    for label, value in (('Company', lead.company), ('Job title', lead.job_title), ('Phone', lead.phone),
                         ('Country', lead.country), ('Hotels', lead.property_count), ('Rooms', lead.room_count), ('PMS', lead.pms),
                         ('Language', lead.language), ('Page', lead.source_page), ('Campaign', lead.utm_campaign)):
        if value:
            lines.append(f'{label}: {value}')
    if lead.message:
        lines += ['', lead.message]
    lines += ['', f'{settings.SITE_URL}/{settings.ADMIN_PATH}leads/lead/{lead.pk}/change/']
    try:
        send_mail(f'[ROInsight] {lead.get_kind_display()}: {lead.company or lead.name}', '\n'.join(lines),
                  settings.DEFAULT_FROM_EMAIL, [a for a in to if a], fail_silently=False)
    except Exception:  # the lead is saved; a mail problem must not lose it or show an error to the visitor
        log.exception('Lead %s saved but the notification e-mail failed', lead.pk)


def _handle(request, form_class, kind, template, title, description, faq_page=None, crumb=None, **extra):
    if request.method == 'POST':
        form = form_class(request.POST)
        ip = _ip(request)
        if form.is_spam():
            return redirect(reverse('leads:thanks'))   # say nothing to bots
        if _over_limit(ip):
            form.add_error(None, _('Too many messages from your network. Please try again in an hour or e-mail us.'))
        elif not turnstile.passes(request, kind, ip):
            form.add_error(None, robot_error())
        elif form.is_valid():
            lead = form.save(commit=False)
            lead.kind = kind
            lead.language = translation.get_language() or 'en'
            lead.ip_address = ip
            lead.user_agent = request.META.get('HTTP_USER_AGENT', '')[:300]
            lead.source_page = request.POST.get('source_page', '')[:240]
            lead.referrer = request.POST.get('referrer', '')[:400]
            for key in ('utm_source', 'utm_medium', 'utm_campaign'):
                setattr(lead, key, request.POST.get(key, '')[:120])
            lead.save()
            _notify(lead)
            return redirect(reverse('leads:thanks') + ('?kind=demo' if kind == Lead.DEMO else ''))
    else:
        form = form_class()
    return render_page(request, template, title=title, description=description, faq_page=faq_page,
                       crumbs=[(crumb or title, None)], form=form, captcha_action=kind, **extra)


@never_cache
def demo(request):
    return _handle(request, DemoForm, Lead.DEMO, 'pages/demo.html', _('Book a demo: hotel BI and forecasting'),
                   _('See ROInsight with sample hotel data in 30 minutes: the dashboard, the reports and the AI forecast, '
                     'with straight answers about setup with your PMS.'),
                   faq_page='demo', crumb=_('Book a demo'))


@never_cache
def contact(request):
    return _handle(request, ContactForm, Lead.CONTACT, 'pages/contact.html', _('Contact us'),
                   _('Questions about ROInsight, partnerships or press. We reply within one working day.'),
                   offices=Office.active())


def thanks(request):
    return render_page(request, 'pages/thanks.html', title=_('Thank you'), description='', noindex=True,
                       is_demo=request.GET.get('kind') == 'demo')
