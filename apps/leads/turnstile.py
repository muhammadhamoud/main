"""Cloudflare Turnstile check for the demo, contact and job application forms. It sits on top of the existing checks
(hidden field, signed time stamp, per-IP limit). With no keys in .env it is off.
Setup of the Cloudflare account and widget: marketing/accounts/cloudflare_turnstile.md."""
import json
import logging
import urllib.parse
import urllib.request

from django.conf import settings

log = logging.getLogger(__name__)
VERIFY_URL = 'https://challenges.cloudflare.com/turnstile/v0/siteverify'
FIELD = 'cf-turnstile-response'   # the hidden input Turnstile's widget fills in


def enabled():
    return bool(settings.TURNSTILE_SITE_KEY and settings.TURNSTILE_SECRET_KEY)


def passes(request, action, ip=None):
    """True when Cloudflare confirms the token (and it was made for this form's action), or when Turnstile is off.
    If Cloudflare cannot be reached the form is accepted: the other checks still apply, and an outage never loses a lead.
    A token is single use and valid for 5 minutes; the widget renews it on the page by itself."""
    if not enabled():
        return True
    token = request.POST.get(FIELD, '')
    if not token or len(token) > 2048:
        return False
    data = urllib.parse.urlencode({'secret': settings.TURNSTILE_SECRET_KEY, 'response': token,
                                   **({'remoteip': ip} if ip else {})}).encode()
    try:
        with urllib.request.urlopen(VERIFY_URL, data, timeout=5) as resp:
            result = json.load(resp)
    except Exception:
        log.warning('Turnstile check could not reach Cloudflare; form accepted', exc_info=True)
        return True
    if not result.get('success'):
        log.info('Turnstile refused a %s form: %s', action, result.get('error-codes'))
        return False
    return result.get('action') in (None, '', action)
