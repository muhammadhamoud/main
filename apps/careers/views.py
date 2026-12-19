import logging
import os

from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache

from apps.leads import background, turnstile
from apps.leads.views import already_saved, robot_error, _ip, _over_limit
from apps.web.models import SiteSettings
from apps.web.views import render_page

from .forms import ApplicationForm
from .models import Application, JobOpening

log = logging.getLogger(__name__)


def _notify(app):
    """A short notice to the hiring inbox. The résumé is not attached: it stays on the server, behind the admin."""
    s = SiteSettings.load()
    lines = [f'{app.job_title or "Open application"}: {app.name} <{app.email}>', '']
    for label, value in (('Phone', app.phone), ('Based in', app.location), ('LinkedIn', app.linkedin_url),
                         ('Language', app.language)):
        if value:
            lines.append(f'{label}: {value}')
    if app.message:
        lines += ['', app.message]
    lines += ['', f'{settings.SITE_URL}/{settings.ADMIN_PATH}careers/application/{app.pk}/change/']
    # the application is saved; the e-mail goes in the background and a mail problem is only logged
    background.run(f'application-{app.pk}-mail', _send, app.pk,
                   f'[ROInsight careers] {app.job_title or "Open application"}: {app.name}', '\n'.join(lines),
                   [s.careers_email or s.contact_email])


def _send(app_pk, subject, body, to):
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [a for a in to if a], fail_silently=False)
    except Exception:
        log.exception('Application %s saved but the notification e-mail failed', app_pk)


def _apply(request, job):
    """Returns (form, redirect or None)."""
    if request.method != 'POST':
        return ApplicationForm(), None
    form = ApplicationForm(request.POST, request.FILES)
    ip = _ip(request)
    if form.is_spam():
        return form, redirect(reverse('careers:thanks'))
    if _over_limit(ip):
        form.add_error(None, _('Too many messages from your network. Please try again in an hour or e-mail us.'))
        return form, None
    ok, codes = turnstile.check(request, 'apply', ip)
    if not ok and turnstile.DUPLICATE in codes and already_saved(Application.objects.all(), request.POST.get('email')):
        return form, redirect(reverse('careers:thanks'))   # a second click on the same form
    if not ok:
        form.add_error(None, robot_error())
    elif form.is_valid():
        app = form.save(commit=False)
        app.job = job
        app.job_title = job.title if job else ''
        app.resume_name = os.path.basename(request.FILES['resume'].name)[:200]
        app.language = translation.get_language() or 'en'
        app.ip_address = ip
        app.user_agent = request.META.get('HTTP_USER_AGENT', '')[:300]
        app.save()
        _notify(app)
        return form, redirect(reverse('careers:thanks'))
    return form, None


@never_cache
def careers(request):
    form, done = _apply(request, None)
    if done:
        return done
    return render_page(request, 'careers/list.html', title=_('Careers: jobs in hospitality data and revenue'),
                       description=_('Open positions at ROInsight. Join a team from revenue management, commercial, sales, '
                                     'marketing and data science, or send an open application.'),
                       faq_page='careers', crumbs=[(_('Careers'), None)], jobs=list(JobOpening.open_roles()), form=form)


@never_cache
def job(request, slug):
    role = get_object_or_404(JobOpening.open_roles(), slug=slug)
    form, done = _apply(request, role)
    if done:
        return done
    return render_page(request, 'careers/job.html', title=_('%(title)s: open position') % {'title': role.title_text},
                       description=role.summary_text, crumbs=[(_('Careers'), 'careers:list'), (role.title_text, None)],
                       job=role, form=form)


def thanks(request):
    return render_page(request, 'careers/thanks.html', title=_('Application received'), description='', noindex=True)
