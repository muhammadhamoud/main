import logging
import time
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache

from apps.web.models import Office, SiteSettings
from apps.web.views import render_page

from . import background, turnstile
from .forms import ContactForm, DemoForm
from .models import Lead

log = logging.getLogger(__name__)


def robot_error():
    return _('We could not confirm that you are a person. Please send the form again, or e-mail us.')


def _ip(request):
    fwd = request.META.get('HTTP_X_FORWARDED_FOR', '')
    return (fwd.split(',')[0].strip() if fwd else request.META.get('REMOTE_ADDR')) or None


def already_saved(queryset, email, wait=4.0):
    """True when a form from this e-mail address was saved in the last 10 minutes. Used when Cloudflare says a token
    was already used: that is a second click on the same form, so the visitor gets the thank-you page instead of an
    error. The first click's request may still be running, so this waits a few seconds for its row."""
    email = (email or '').strip()
    if not email:
        return False
    deadline = time.monotonic() + wait
    while True:
        if queryset.filter(email__iexact=email, created_at__gte=timezone.now() - timedelta(minutes=10)).exists():
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.5)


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
    # the lead is saved; the e-mail goes in the background, and a mail problem is logged, never shown to the visitor
    background.run(f'lead-{lead.pk}-mail', _send, lead.pk, f'[ROInsight] {lead.get_kind_display()}: {lead.company or lead.name}',
                   '\n'.join(lines), [a for a in to if a])


def _send(lead_pk, subject, body, to):
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, to, fail_silently=False)
    except Exception:
        log.exception('Lead %s saved but the notification e-mail failed', lead_pk)


def _handle(request, form_class, kind, template, title, description, faq_page=None, crumb=None, **extra):
    if request.method == 'POST':
        form = form_class(request.POST)
        ip = _ip(request)
        if form.is_spam():
            return redirect(reverse('leads:thanks'))   # say nothing to bots
        if _over_limit(ip):
            form.add_error(None, _('Too many messages from your network. Please try again in an hour or e-mail us.'))
            return render_page(request, template, title=title, description=description, faq_page=faq_page,
                               crumbs=[(crumb or title, None)], form=form, captcha_action=kind, **extra)
        ok, codes = turnstile.check(request, kind, ip)
        if not ok and turnstile.DUPLICATE in codes and already_saved(Lead.objects.filter(kind=kind), request.POST.get('email')):
            return redirect(reverse('leads:thanks') + ('?kind=demo' if kind == Lead.DEMO else ''))   # a second click
        if not ok:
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
