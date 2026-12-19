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


DUPLICATE = 'timeout-or-duplicate'   # Cloudflare's code for a token already used (double click) or older than 5 minutes


def check(request, action, ip=None):
    """Returns (ok, error_codes). ok is True when Cloudflare confirms the token (made for this form's action), or when
    Turnstile is off. If Cloudflare cannot be reached the form is accepted: the other checks still apply, and an
    outage never loses a lead. A token is single use and valid for 5 minutes; the widget renews it on the page."""
    if not enabled():
        return True, []
    token = request.POST.get(FIELD, '')
    if not token or len(token) > 2048:
        log.warning('Turnstile: %s form sent without a token', action)
        return False, ['missing-input-response']
    data = urllib.parse.urlencode({'secret': settings.TURNSTILE_SECRET_KEY, 'response': token,
                                   **({'remoteip': ip} if ip else {})}).encode()
    try:
        with urllib.request.urlopen(VERIFY_URL, data, timeout=5) as resp:
            result = json.load(resp)
    except Exception:
        log.warning('Turnstile check could not reach Cloudflare; form accepted', exc_info=True)
        return True, []
    codes = list(result.get('error-codes') or [])
    if not result.get('success'):
        log.warning('Turnstile refused a %s form: %s (hostname %s)', action, codes, result.get('hostname'))
        return False, codes
    if result.get('action') not in (None, '', action):
        log.warning('Turnstile token was made for the %s form, not %s', result.get('action'), action)
        return False, ['action-mismatch']
    return True, []


def passes(request, action, ip=None):
    return check(request, action, ip)[0]
