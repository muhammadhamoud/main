"""The menus. One place for the header (mega menu), the mobile drawer, the footer and the JSON-LD site navigation
(which helps search engines show sitelinks under the home page result)."""
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from . import analyses, copy


def _item(label, url_name, desc='', icon='', args=None):
    return {'label': label, 'url_name': url_name, 'desc': desc, 'icon': icon, 'args': args or []}


PLATFORM = ([_item(_('AI Agent'), 'web:ai', _('Ask your data in plain words. Answers come with the figures.'), 'sparkle')]
            + [_item(f['label'], 'web:feature', f['short'], f['icon'], [f['slug']]) for f in copy.FEATURES])

ANALYSIS = [_item(a['label'], 'web:analysis', a['short'], a['icon'], [a['slug']]) for a in analyses.ANALYSES]

SOLUTIONS = [_item(s['label'], 'web:solution', s['short'], s['icon'], [s['slug']]) for s in copy.SOLUTIONS]

RESOURCES = [
    _item(_('Blog'), 'blog:list', _('Revenue management, hotel data and PMS, in plain words.'), 'book'),
    _item(_('Integrations'), 'web:integrations', _('PMS, POS, finance and more. Connected in one day.'), 'network'),
    _item(_('Data we collect'), 'web:data', _('Exactly what we collect. No guest PII.'), 'eye'),
    _item(_('Security'), 'web:security', _('How your data is collected, stored and protected.'), 'lock'),
    _item(_('About'), 'web:about', _('Who we are and what we are building.'), 'building'),
    _item(_('Careers'), 'careers:list', _('Open positions and open applications.'), 'briefcase'),
    _item(_('Contact'), 'leads:contact', _('Questions about the platform or a partnership.'), 'mail'),
]

# The main sections, in order: header links and the sitelinks hint (SiteNavigationElement).
MAIN = [
    _item(_('Platform'), 'web:platform'), _item(_('Analysis'), 'web:analyses'), _item(_('AI'), 'web:ai'), _item(_('Reports'), 'web:reports'), _item(_('Solutions'), 'web:solutions'),
    _item(_('Integrations'), 'web:integrations'), _item(_('Pricing'), 'web:pricing'), _item(_('Blog'), 'blog:list'),
    _item(_('Book a demo'), 'leads:demo'),
]


def resolve(items):
    return [{**it, 'url': reverse(it['url_name'], args=it['args'])} for it in items]


def menus():
    return {
        'platform': resolve(PLATFORM),
        'analysis': resolve(ANALYSIS),
        'solutions': resolve(SOLUTIONS),
        'resources': resolve(RESOURCES),
        'main': resolve(MAIN),
    }
