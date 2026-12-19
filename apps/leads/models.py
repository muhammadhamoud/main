from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

LANGUAGE_CHOICES = [(code, name) for code, name in settings.LANGUAGES]


class Lead(models.Model):
    """A demo request or a contact message. The site only collects; sales follows up from the admin."""
    DEMO, CONTACT = 'demo', 'contact'
    KINDS = [(DEMO, 'Demo request'), (CONTACT, 'Contact message')]
    STATUSES = [('new', 'New'), ('contacted', 'Contacted'), ('qualified', 'Qualified'), ('won', 'Won'),
                ('lost', 'Lost'), ('spam', 'Spam')]
    PROPERTY_COUNTS = [('1', '1'), ('2-10', '2–10'), ('11-50', '11–50'), ('51-200', '51–200'), ('200+', '200+')]

    kind = models.CharField(max_length=10, choices=KINDS, default=DEMO)
    status = models.CharField(max_length=12, choices=STATUSES, default='new')
    name = models.CharField(max_length=120)
    email = models.EmailField()
    company = models.CharField(max_length=160, blank=True)
    job_title = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    country = models.CharField(max_length=80, blank=True)
    property_count = models.CharField(max_length=10, choices=PROPERTY_COUNTS, blank=True)
    room_count = models.PositiveIntegerField('Rooms', null=True, blank=True,
                                             validators=[MinValueValidator(1), MaxValueValidator(1_000_000)], help_text='Total rooms across their properties.')
    pms = models.CharField('PMS', max_length=80, blank=True, help_text='The property management system they use.')
    message = models.TextField(blank=True)
    consent = models.BooleanField(default=False, help_text='Agreed to be contacted about ROInsight.')

    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='en')
    source_page = models.CharField(max_length=240, blank=True)
    referrer = models.CharField(max_length=400, blank=True)
    utm_source = models.CharField(max_length=120, blank=True)
    utm_medium = models.CharField(max_length=120, blank=True)
    utm_campaign = models.CharField(max_length=120, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=300, blank=True)

    notes = models.TextField(blank=True, help_text='Internal notes (never shown to the visitor).')
    notified_at = models.DateTimeField('E-mailed at', null=True, blank=True, help_text='When the notification e-mail was accepted by the mail server.')
    notify_error = models.CharField('E-mail error', max_length=300, blank=True, help_text='Why the last notification e-mail failed.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['status', 'created_at'])]

    def __str__(self):
        return f'{self.get_kind_display()}: {self.name} ({self.company or self.email})'
