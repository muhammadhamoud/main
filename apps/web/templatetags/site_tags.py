"""Template helpers: line icons, JSON-LD, absolute URLs, Markdown."""
import json

from django import template
from django.conf import settings
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from apps.web.markdown import render_markdown

register = template.Library()

# 24 x 24 line icons, stroke = currentColor. Drawn for this site; kept small on purpose.
ICONS = {
    'gauge': '<path d="M12 14l4-4"/><path d="M3.3 17a9 9 0 1 1 17.4 0"/><circle cx="12" cy="14" r="1.2"/>',
    'chart': '<path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M22 20H2"/>',
    'trend': '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    'layers': '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>',
    'pulse': '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    'shield': '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6l8-3z"/><path d="M9 12l2 2 4-4"/>',
    'building': '<path d="M4 21V5l8-2v18"/><path d="M12 8l8 2v11"/><path d="M8 8v.01M8 12v.01M8 16v.01M16 13v.01M16 17v.01"/><path d="M2 21h20"/>',
    'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    'briefcase': '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M3 13h18"/>',
    'book': '<path d="M4 4.5A1.5 1.5 0 0 1 5.5 3H20v15H5.5A1.5 1.5 0 0 0 4 19.5v-15z"/><path d="M4 19.5A1.5 1.5 0 0 0 5.5 21H20"/>',
    'lock': '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    'arrow': '<path d="M5 12h14"/><path d="M13 6l6 6-6 6"/>',
    'chevron': '<path d="M6 9l6 6 6-6"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
    'close': '<path d="M6 6l12 12M18 6L6 18"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
    'server': '<rect x="3" y="4" width="18" height="7" rx="1.5"/><rect x="3" y="13" width="18" height="7" rx="1.5"/><path d="M7 7.5v.01M7 16.5v.01"/>',
    'eye': '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    'key': '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9"/><path d="M17 6l3 3"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    'phone': '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
    'sparkle': '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6"/>',
    'download': '<path d="M12 4v11"/><path d="M7 10l5 5 5-5"/><path d="M4 20h16"/>',
    'linkedin': '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>',
    'x': '<path d="M4 4l16 16M20 4L4 20"/>',
    'youtube': '<rect x="2.5" y="5.5" width="19" height="13" rx="3.5"/><path d="M10 9.5v5l4.5-2.5z"/>',
    'rss': '<path d="M5 19v.01"/><path d="M5 12a7 7 0 0 1 7 7"/><path d="M5 5a14 14 0 0 1 14 14"/>',
}


@register.simple_tag
def icon(name, cls='h-5 w-5', stroke='1.6'):
    body = ICONS.get(name, '')
    return format_html('<svg class="{}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{}" '
                       'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>',
                       cls, stroke, mark_safe(body))


@register.filter
def jsonld(data):
    """A dict as a <script type="application/ld+json"> body (closing tags escaped)."""
    text = json.dumps(data, ensure_ascii=False, default=str).replace('</', '<\\/')
    return mark_safe(text)


@register.filter
def absolute(url):
    if not url:
        return ''
    return url if url.startswith('http') else settings.SITE_URL + url


@register.filter
def markdown(text):
    return mark_safe(render_markdown(text))


@register.simple_tag(takes_context=True)
def structured_data(context):
    """schema.org JSON-LD for the page: Organization, WebSite, WebPage, breadcrumbs, FAQs and, on a post, the
    BlogPosting. One @graph so search engines and AI assistants read who we are and what the page is."""
    from django.templatetags.static import static
    from django.urls import reverse
    from django.utils.translation import gettext as _

    site_url = settings.SITE_URL
    s = context.get('site')
    org_id, web_id = f'{site_url}/#organization', f'{site_url}/#website'
    url = context.get('canonical_url', site_url)
    lang = context.get('LANG', 'en')
    title = context.get('page_title', '')
    description = context.get('page_description', '')
    org = {
        '@type': 'Organization', '@id': org_id, 'name': 'Zyenth', 'url': site_url,
        'logo': {'@type': 'ImageObject', 'url': site_url + static('img/icons/icon-512.png'), 'width': 512, 'height': 512},
        'description': 'Revenue intelligence for hotels on Oracle OPERA PMS: dashboards, Power BI reports, budget and forecast.',
    }
    if s:
        if s.legal_name:
            org['legalName'] = s.legal_name
        org['sameAs'] = [u for _n, u in s.social_links]
        org['contactPoint'] = [{'@type': 'ContactPoint', 'contactType': 'sales', 'email': s.sales_email,
                                'availableLanguage': ['English', 'Arabic', 'French']}]
    graph = [
        org,
        {'@type': 'WebSite', '@id': web_id, 'url': site_url, 'name': 'Zyenth', 'publisher': {'@id': org_id},
         'inLanguage': ['en', 'ar', 'fr']},
        {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': description,
         'isPartOf': {'@id': web_id}, 'inLanguage': lang},
    ]
    if context.get('is_home'):
        graph.append({
            '@type': 'SoftwareApplication', 'name': 'Zyenth', 'applicationCategory': 'BusinessApplication',
            'applicationSubCategory': 'Hotel revenue management and business intelligence',
            'operatingSystem': 'Web browser', 'url': settings.APP_URL, 'publisher': {'@id': org_id},
            'featureList': ['Performance dashboard', 'Power BI reports', 'Budget and forecast', 'Opera code mappings',
                            'Daily data health monitoring', 'Role-based access per property'],
            'offers': {'@type': 'Offer', 'availability': 'https://schema.org/InStock', 'price': '0',
                       'priceCurrency': 'USD', 'description': 'Pricing on request'},
        })
    crumbs = context.get('crumbs') or []
    if crumbs:
        items = [{'@type': 'ListItem', 'position': 1, 'name': _('Home'), 'item': site_url + reverse('web:home')}]
        for i, (name, target) in enumerate(crumbs, start=2):
            item = {'@type': 'ListItem', 'position': i, 'name': str(name)}
            item['item'] = site_url + target if target else url
            items.append(item)
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': items})
    faqs = context.get('faqs') or []
    if faqs:
        graph.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': f.question, 'acceptedAnswer': {'@type': 'Answer', 'text': f.answer}} for f in faqs]})
    post = context.get('post')
    if post is not None:
        author = {'@type': 'Person', 'name': post.author.name} if post.author else {'@id': org_id}
        if post.author and post.author.linkedin_url:
            author['sameAs'] = [post.author.linkedin_url]
        graph.append({
            '@type': 'BlogPosting', 'headline': post.title, 'description': post.description, 'inLanguage': post.language,
            'datePublished': post.published_at.isoformat(), 'dateModified': post.updated_at.isoformat(),
            'author': author, 'publisher': {'@id': org_id}, 'mainEntityOfPage': {'@id': url + '#webpage'},
            'image': site_url + (post.cover.url if post.cover else static('img/og-default.png')),
            'keywords': post.tag_list, 'wordCount': len(post.body.split()),
            'articleSection': post.category.label if post.category else None,
        })
    return jsonld({'@context': 'https://schema.org', '@graph': graph})


@register.simple_tag
def demo(name):
    """Fictional figures for a product picture: {% demo 'dashboard' as d %}."""
    from apps.web.demo_data import ALL
    return ALL[name]()
