"""Open positions on /careers/ and the applications sent to them. The site only collects applications; the hiring
team reviews them in the admin. A position with no open roles is fine: the page then offers an open application."""
import os
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.web.markdown import render_markdown
from apps.web.models import Office, Translated

from .storage import private_storage

LANGUAGE_CHOICES = [(code, name) for code, name in settings.LANGUAGES]


class JobOpening(Translated, models.Model):
    TYPES = [('full-time', 'Full time'), ('part-time', 'Part time'), ('contract', 'Contract'), ('internship', 'Internship')]
    WORKPLACES = [('on-site', 'On site'), ('hybrid', 'Hybrid'), ('remote', 'Remote')]
    # schema.org JobPosting employmentType values
    SCHEMA_TYPES = {'full-time': 'FULL_TIME', 'part-time': 'PART_TIME', 'contract': 'CONTRACTOR', 'internship': 'INTERN'}

    slug = models.SlugField(max_length=80, unique=True)
    title = models.CharField(max_length=120)
    title_ar = models.CharField(max_length=120, blank=True)
    title_fr = models.CharField(max_length=120, blank=True)
    department = models.CharField(max_length=80, blank=True, help_text='e.g. "Revenue management", "Data science".')
    department_ar = models.CharField(max_length=80, blank=True)
    department_fr = models.CharField(max_length=80, blank=True)
    office = models.ForeignKey(Office, null=True, blank=True, on_delete=models.SET_NULL, related_name='jobs',
                               help_text='Where the role is based. Empty for a fully remote role.')
    employment_type = models.CharField(max_length=12, choices=TYPES, default='full-time')
    workplace = models.CharField(max_length=8, choices=WORKPLACES, default='on-site')
    summary = models.CharField(max_length=240, help_text='One or two sentences, shown in the list of open positions.')
    summary_ar = models.CharField(max_length=240, blank=True)
    summary_fr = models.CharField(max_length=240, blank=True)
    description = models.TextField(help_text='Markdown: what the person will do, what we look for, how we hire.')
    description_ar = models.TextField(blank=True)
    description_fr = models.TextField(blank=True)
    is_open = models.BooleanField(default=True, help_text='Untick to take the role off the site.')
    closes_on = models.DateField(null=True, blank=True, help_text='The role disappears after this date. Empty = open until you untick it.')
    order = models.PositiveSmallIntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = 'Job opening'

    def __str__(self):
        return self.title

    @classmethod
    def open_roles(cls):
        today = timezone.localdate()
        return cls.objects.filter(is_open=True).filter(Q(closes_on__isnull=True) | Q(closes_on__gte=today)).select_related('office')

    def get_absolute_url(self):
        return reverse('careers:job', args=[self.slug])

    @property
    def title_text(self):
        return self.tr('title')

    @property
    def department_text(self):
        return self.tr('department')

    @property
    def summary_text(self):
        return self.tr('summary')

    @property
    def description_html(self):
        return render_markdown(self.tr('description'))

    @property
    def type_text(self):
        return {'full-time': _('Full time'), 'part-time': _('Part time'), 'contract': _('Contract'),
                'internship': _('Internship')}[self.employment_type]

    @property
    def workplace_text(self):
        return {'on-site': _('On site'), 'hybrid': _('Hybrid'), 'remote': _('Remote')}[self.workplace]

    @property
    def place_text(self):
        if self.office:
            return f'{self.office.city_text}, {self.office.country_text}'
        return _('Remote')


def resume_path(instance, filename):
    ext = os.path.splitext(filename)[1].lower()
    return f'resumes/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{ext}'


class Application(models.Model):
    STATUSES = [('new', 'New'), ('reviewing', 'Reviewing'), ('interview', 'Interview'), ('offer', 'Offer'),
                ('hired', 'Hired'), ('rejected', 'Not a fit'), ('spam', 'Spam')]

    job = models.ForeignKey(JobOpening, null=True, blank=True, on_delete=models.SET_NULL, related_name='applications',
                            help_text='Empty = open application.')
    job_title = models.CharField('Applied for', max_length=120, blank=True, help_text='The role title when they applied.')
    status = models.CharField(max_length=12, choices=STATUSES, default='new')
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    location = models.CharField('Based in', max_length=120, blank=True)
    linkedin_url = models.URLField('LinkedIn profile', blank=True)
    message = models.TextField(blank=True)
    resume = models.FileField(upload_to=resume_path, storage=private_storage, max_length=200)
    resume_name = models.CharField('Original file name', max_length=200, blank=True)
    consent = models.BooleanField(default=False, help_text='Agreed that ROInsight keeps the application to consider them for roles.')

    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='en')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=300, blank=True)
    notes = models.TextField(blank=True, help_text='Internal notes (never shown to the applicant).')
    notified_at = models.DateTimeField('E-mailed at', null=True, blank=True, help_text='When the notification e-mail was accepted by the mail server.')
    notify_error = models.CharField('E-mail error', max_length=300, blank=True, help_text='Why the last notification e-mail failed.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['status', 'created_at'])]

    def __str__(self):
        return f'{self.name}: {self.job_title or "Open application"}'


@receiver(post_delete, sender=Application)
def delete_resume_file(sender, instance, **kwargs):
    """Deleting an application in the admin also deletes the résumé from disk."""
    if instance.resume:
        instance.resume.delete(save=False)
