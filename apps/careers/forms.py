"""The application form. Same spam checks as the demo and contact forms (hidden field, signed time stamp; the per-IP
limit is in views.py). The résumé must be a PDF or Word file, checked by its first bytes, not only its name."""
import os

from django import forms
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from apps.leads.forms import BaseLeadForm

from .models import Application

EXTENSIONS = {'.pdf': (b'%PDF',), '.docx': (b'PK\x03\x04',), '.doc': (b'\xd0\xcf\x11\xe0',)}


class ApplicationForm(BaseLeadForm):
    consent = forms.BooleanField(required=True, label=_('I agree that ROInsight keeps my application and résumé to consider me for roles.'))

    class Meta:
        model = Application
        fields = ['name', 'email', 'phone', 'location', 'linkedin_url', 'message', 'resume', 'consent']
        labels = {
            'name': _('Full name'), 'email': _('E-mail'), 'phone': _('Phone (optional)'),
            'location': _('Where are you based? (optional)'), 'linkedin_url': _('LinkedIn profile (optional)'),
            'message': _('Tell us about yourself (optional)'), 'resume': _('Résumé (PDF or Word, up to 5 MB)'),
        }
        widgets = {
            'linkedin_url': forms.URLInput(attrs={'placeholder': 'https://www.linkedin.com/in/…', 'dir': 'ltr'}),
            'message': forms.Textarea(attrs={'rows': 4}),
            'resume': forms.FileInput(attrs={'accept': '.pdf,.doc,.docx'}),
        }

    def clean_resume(self):
        f = self.cleaned_data['resume']
        ext = os.path.splitext(f.name)[1].lower()
        if ext not in EXTENSIONS:
            raise forms.ValidationError(_('Please upload a PDF or Word file.'))
        if f.size > settings.CAREERS_MAX_RESUME_MB * 1024 * 1024:
            raise forms.ValidationError(_('The file is larger than 5 MB.'))
        head = f.read(8)
        f.seek(0)
        if not head.startswith(EXTENSIONS[ext]):
            raise forms.ValidationError(_('Please upload a PDF or Word file.'))
        return f
