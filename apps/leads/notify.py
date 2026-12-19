"""Notification e-mails for demo requests, contact messages and job applications.

The row is saved first; the e-mail goes afterwards, in a background thread (background.py). Each row records the
result: `notified_at` when the mail server accepted the e-mail, `notify_error` when it did not. Rows that were never
e-mailed (a failure, or a thread the web server stopped) are sent again by `python manage.py send_lead_mails`
(by hand, or as a cron job) and by the admin action "Send the notification e-mail again"."""
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from apps.web.models import SiteSettings

from . import background

log = logging.getLogger(__name__)


def lead_mail(lead):
    """(subject, body, recipients) for a demo request or contact message."""
    s = SiteSettings.load()
    to = list(dict.fromkeys(a for a in [*settings.LEADS_NOTIFY, s.sales_email] if a))
    lines = [f'{lead.get_kind_display()} from {lead.name} <{lead.email}>', '']
    for label, value in (('Company', lead.company), ('Job title', lead.job_title), ('Phone', lead.phone),
                         ('Country', lead.country), ('Hotels', lead.property_count), ('Rooms', lead.room_count), ('PMS', lead.pms),
                         ('Language', lead.language), ('Page', lead.source_page), ('Campaign', lead.utm_campaign)):
        if value:
            lines.append(f'{label}: {value}')
    if lead.message:
        lines += ['', lead.message]
    lines += ['', f'{settings.SITE_URL}/{settings.ADMIN_PATH}leads/lead/{lead.pk}/change/']
    return f'[ROInsight] {lead.get_kind_display()}: {lead.company or lead.name}', '\n'.join(lines), to


def application_mail(app):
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
    to = [a for a in [s.careers_email or s.contact_email] if a]
    return f'[ROInsight careers] {app.job_title or "Open application"}: {app.name}', '\n'.join(lines), to


def builder(obj):
    return application_mail if obj._meta.label == 'careers.Application' else lead_mail


def send_now(obj):
    """Sends the notification for one saved Lead or Application and records the result on its row.
    Returns '' when the mail server accepted it, otherwise the error text. Never raises."""
    try:
        message = builder(obj)(obj)
    except Exception as e:
        log.exception('Could not build the notification for %s %s', type(obj).__name__, obj.pk)
        return _failed(type(obj), obj.pk, e)
    return deliver(type(obj), obj.pk, *message)


def deliver(model, pk, subject, body, to):
    try:
        if not to:
            raise ValueError('no recipient: set LEADS_NOTIFY in .env or the e-mails in Site settings')
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, to, fail_silently=False)
    except Exception as e:
        log.exception('%s %s saved but the notification e-mail failed', model.__name__, pk)
        return _failed(model, pk, e)
    _record(model, pk, notified_at=timezone.now(), notify_error='')
    return ''


def _failed(model, pk, e):
    error = f'{timezone.localtime():%Y-%m-%d %H:%M} {type(e).__name__}: {e}'[:300]
    _record(model, pk, notify_error=error)
    return error


def _record(model, pk, **values):
    try:
        model.objects.filter(pk=pk).update(**values)
    except Exception:   # the e-mail result is a convenience; never let it break anything
        log.exception('Could not record the e-mail result on %s %s', model.__name__, pk)


def send(obj):
    """The notification for a row the visitor just saved. The message is built here (it reads Site settings); only
    sending it and recording the result run in the background, so the page answers at once."""
    try:
        message = builder(obj)(obj)
    except Exception as e:
        log.exception('Could not build the notification for %s %s', type(obj).__name__, obj.pk)
        _failed(type(obj), obj.pk, e)
        return
    background.run(f'{obj._meta.model_name}-{obj.pk}-mail', deliver, type(obj), obj.pk, *message)
