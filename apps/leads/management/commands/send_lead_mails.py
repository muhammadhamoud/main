"""Sends the notification e-mail for demo requests, contact messages and job applications that were never e-mailed
(the mail server failed, or the web server stopped the background thread). Safe to run as a cron job, e.g. every
10 minutes. Rows newer than 2 minutes are left alone, since their own thread may still be sending.

    python manage.py send_lead_mails            # last 3 days
    python manage.py send_lead_mails --days 30 --dry-run
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.careers.models import Application
from apps.leads import notify
from apps.leads.models import Lead


class Command(BaseCommand):
    help = 'Send the notification e-mail for leads and job applications that were never e-mailed.'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=3, help='How far back to look (default 3).')
        parser.add_argument('--dry-run', action='store_true', help='List them, send nothing.')

    def handle(self, *args, days, dry_run, **options):
        now = timezone.now()
        sent = failed = 0
        for model in (Lead, Application):
            rows = (model.objects.filter(notified_at__isnull=True, created_at__gte=now - timedelta(days=days),
                                         created_at__lte=now - timedelta(minutes=2))
                    .exclude(status='spam').order_by('created_at'))
            for row in rows:
                label = f'{model.__name__} {row.pk} ({row.email}, {timezone.localtime(row.created_at):%Y-%m-%d %H:%M})'
                if dry_run:
                    self.stdout.write(f'would send: {label}{"  last error: " + row.notify_error if row.notify_error else ""}')
                    continue
                error = notify.send_now(row)
                if error:
                    failed += 1
                    self.stderr.write(f'FAILED {label}: {error}')
                else:
                    sent += 1
                    self.stdout.write(f'sent {label}')
        if not dry_run:
            self.stdout.write(f'{sent} sent, {failed} failed.')
