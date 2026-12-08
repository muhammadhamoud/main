"""The menus. One place for the header (mega menu), the mobile drawer and the footer."""
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


def _item(label, url_name, anchor='', desc='', icon=''):
    return {'label': label, 'url_name': url_name, 'anchor': anchor, 'desc': desc, 'icon': icon}


PLATFORM = [
    _item(_('Dashboard'), 'web:platform', 'dashboard', _('Revenue, RevPAR, occupancy and ADR against budget and last year.'), 'gauge'),
    _item(_('Power BI reports'), 'web:platform', 'reports', _('Stay, booking, mix and reservation reports, embedded.'), 'chart'),
    _item(_('Budget & forecast'), 'web:platform', 'forecast', _('System forecast, your own versions, budget by month.'), 'trend'),
    _item(_('Code mappings'), 'web:platform', 'mappings', _('PMS codes mapped to one standard across hotels.'), 'layers'),
    _item(_('Data health'), 'web:platform', 'data', _('Every daily file checked, every gap flagged.'), 'pulse'),
    _item(_('Users & access'), 'web:platform', 'access', _('Roles per property, clusters and portfolios.'), 'shield'),
]

SOLUTIONS = [
    _item(_('Hotels'), 'web:solutions', 'hotels', _('One property, every number in one place.'), 'building'),
    _item(_('Hotel groups'), 'web:solutions', 'groups', _('Compare properties like for like.'), 'grid'),
    _item(_('Owners & asset managers'), 'web:solutions', 'owners', _('Portfolio performance without the spreadsheets.'), 'briefcase'),
]

RESOURCES = [
    _item(_('Blog'), 'blog:list', '', _('Revenue management, hotel data and PMS, in plain words.'), 'book'),
    _item(_('Security'), 'web:security', '', _('How your data is collected, stored and protected.'), 'lock'),
    _item(_('Contact'), 'leads:contact', '', _('Questions about the platform or a partnership.'), 'mail'),
]


def resolve(items):
    out = []
    for it in items:
        url = reverse(it['url_name']) + (f"#{it['anchor']}" if it['anchor'] else '')
        out.append({**it, 'url': url})
    return out


def menus():
    return {
        'platform': resolve(PLATFORM),
        'solutions': resolve(SOLUTIONS),
        'resources': resolve(RESOURCES),
    }
