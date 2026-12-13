"""Demo and contact forms. Spam is stopped without a captcha: a hidden field people never fill, a signed time
stamp (a form sent within 3 seconds of loading, or after a day, is refused) and a per-IP limit (views.py)."""
import time

from django import forms
from django.core import signing
from django.utils.translation import gettext_lazy as _

from .models import Lead

MIN_SECONDS, MAX_SECONDS = 3, 60 * 60 * 24


def new_stamp():
    return signing.dumps(int(time.time()), salt='leads.form')


class BaseLeadForm(forms.ModelForm):
    website = forms.CharField(required=False, label='', widget=forms.TextInput(attrs={'tabindex': '-1', 'autocomplete': 'off'}))
    stamp = forms.CharField(widget=forms.HiddenInput)
    consent = forms.BooleanField(required=True, label=_('I agree to be contacted about ROInsight. No newsletters unless I ask.'))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound:
            self.initial['stamp'] = new_stamp()

    def is_spam(self):
        if self.data.get('website'):
            return True
        try:
            sent = signing.loads(self.data.get('stamp', ''), salt='leads.form')
        except signing.BadSignature:
            return True
        age = time.time() - int(sent)
        return not (MIN_SECONDS <= age <= MAX_SECONDS)


class DemoForm(BaseLeadForm):
    class Meta:
        model = Lead
        fields = ['name', 'email', 'company', 'job_title', 'phone', 'country', 'property_count', 'room_count', 'pms', 'message', 'consent']
        labels = {
            'name': _('Full name'), 'email': _('Work e-mail'), 'company': _('Hotel or company'),
            'job_title': _('Job title'), 'phone': _('Phone (optional)'), 'country': _('Country'),
            'property_count': _('Number of hotels'), 'room_count': _('Total number of rooms (optional)'),
            'pms': _('Which PMS do you use? (optional)'),
            'message': _('What would you like to see? (optional)'),
        }
        widgets = {
            'room_count': forms.NumberInput(attrs={'min': 1, 'max': 1000000, 'inputmode': 'numeric', 'placeholder': _('e.g. 250')}),
            'pms': forms.TextInput(attrs={'placeholder': _('e.g. OPERA Cloud')}),
            'message': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ('company', 'property_count'):
            self.fields[name].required = True
        self.fields['property_count'].choices = [('', '—')] + Lead.PROPERTY_COUNTS


class ContactForm(BaseLeadForm):
    class Meta:
        model = Lead
        fields = ['name', 'email', 'company', 'message', 'consent']
        labels = {'name': _('Full name'), 'email': _('E-mail'), 'company': _('Company (optional)'), 'message': _('Message')}
        widgets = {'message': forms.Textarea(attrs={'rows': 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['message'].required = True
