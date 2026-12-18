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
    # report areas (catalogue)
    'clipboard': '<rect x="6" y="4" width="12" height="17" rx="2"/><path d="M9 4.5V3h6v1.5"/><path d="M9 10h6M9 14h6M9 18h3"/>',
    'trophy': '<path d="M8 4h8v5a4 4 0 0 1-8 0V4z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4"/><path d="M12 13v4M8.5 20h7M10 17h4"/>',
    'coins': '<ellipse cx="9" cy="7" rx="5" ry="2.5"/><path d="M4 7v4c0 1.4 2.2 2.5 5 2.5s5-1.1 5-2.5V7"/><path d="M10 15.5c.6 1.5 2.9 2.5 5.5 2.5 3 0 5.5-1.1 5.5-2.5v-4c0-1.2-1.6-2.1-3.9-2.4"/>',
    'receipt': '<path d="M6 3h12v18l-2-1.4-2 1.4-2-1.4-2 1.4-2-1.4L6 21V3z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    'network': '<circle cx="12" cy="5" r="2"/><circle cx="5" cy="19" r="2"/><circle cx="19" cy="19" r="2"/><path d="M12 7v5M12 12l-6 5.4M12 12l6 5.4"/>',
    'megaphone': '<path d="M4 10v4h3l8 4V6L7 10H4z"/><path d="M7 14l1.2 5H10"/><path d="M18 9.5a3 3 0 0 1 0 5"/>',
    'users': '<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M15.5 4.9a3.2 3.2 0 0 1 0 6.2M17 14.4A6 6 0 0 1 21 20"/>',
    'crown': '<path d="M4 8l4 4 4-7 4 7 4-4-1.5 10h-13L4 8z"/><path d="M6 21h12"/>',
    'award': '<circle cx="12" cy="9" r="5.5"/><path d="M8.6 13.4L7 21l5-2.5 5 2.5-1.6-7.6"/>',
    'leaf': '<path d="M5 19c0-8 5-13 15-14-.5 9.5-6 15-13 15"/><path d="M5 19c3-4 6-6.5 10-8"/>',
    'bed': '<path d="M3 19V6M3 15h18v4"/><path d="M21 15v-3a3 3 0 0 0-3-3h-7v6"/><circle cx="7" cy="11" r="2"/>',
    'sliders': '<path d="M5 4v6M5 14v6M12 4v3M12 11v9M19 4v9M19 17v3"/><path d="M3 12h4M10 9h4M17 15h4"/>',
    'glass': '<path d="M7 3h10l-1 6a4 4 0 0 1-8 0L7 3z"/><path d="M12 13v8M8.5 21h7"/>',
    'ban': '<circle cx="12" cy="12" r="8.5"/><path d="M6 6l12 12"/>',
    'utensils': '<path d="M7 3v8M5 3v5a2 2 0 0 0 4 0V3M7 11v10"/><path d="M17 21V3c-2 1.5-3 4-3 7v3h3"/>',
    'search': '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    'prev': '<path d="M15 6l-6 6 6 6"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/>',
    'moon': '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    'instagram': '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6" fill="currentColor"/>',
    'facebook': '<path d="M14 21v-7.5h2.6l.4-3H14V8.6c0-.9.3-1.5 1.6-1.5H17V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.7 1.4-3.7 3.9v2.3H8.5v3H11V21"/>',
    'tag': '<path d="M3 12V4h8l10 10-8 8L3 12z"/><circle cx="7.5" cy="8.5" r="1.3"/>',
    'database': '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v6c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-6"/><path d="M4.5 11.5v6c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-6"/>',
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
        '@type': 'Organization', '@id': org_id, 'name': 'ROInsight', 'url': site_url,
        'logo': {'@type': 'ImageObject', 'url': site_url + static('img/icons/icon-512.png'), 'width': 512, 'height': 512},
        'description': 'Hospitality data in one place, on any PMS: dashboards, business intelligence reports, AI forecasting, budget and forecast.',
    }
    if s:
        if s.legal_name:
            org['legalName'] = s.legal_name
        same_as = [u for _n, u in s.social_links]
        if same_as:
            org['sameAs'] = same_as
        languages = [str(n) for _c, n in settings.LANGUAGES]
        org['email'] = s.contact_email
        if s.phone:
            org['telephone'] = s.phone.replace(' ', '')
        if s.address:
            org['address'] = s.address
        org['contactPoint'] = [{'@type': 'ContactPoint', 'contactType': 'sales', 'email': s.sales_email,
                                'availableLanguage': languages},
                               {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': s.contact_email,
                                'availableLanguage': languages}]
        if s.phone:
            org['contactPoint'][1]['telephone'] = s.phone.replace(' ', '')
    graph = [
        org,
        {'@type': 'WebSite', '@id': web_id, 'url': site_url, 'name': 'ROInsight', 'alternateName': 'roinsight.com',
         'publisher': {'@id': org_id},
         'inLanguage': [c for c, _n in settings.LANGUAGES]},
        {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': description,
         'isPartOf': {'@id': web_id}, 'inLanguage': lang},
    ]
    if context.get('is_home'):
        graph.append({
            '@type': 'SoftwareApplication', 'name': 'ROInsight', 'applicationCategory': 'BusinessApplication',
            'applicationSubCategory': 'Hospitality revenue management and business intelligence',
            'operatingSystem': 'Web browser', 'url': settings.APP_URL, 'publisher': {'@id': org_id},
            'featureList': ['Performance dashboard', 'Revenue alerts and recommendations', 'Business intelligence reporting', 'AI and machine learning forecasting', 'PMS code mappings',
                            'Daily data health monitoring', 'Role-based access per property', 'AI assistant that answers questions about hotel data',
                            'Meeting presentations with PowerPoint export', 'Meeting minutes and action tracking', 'Commercial strategy tracking'],
        })
        # The main sections: a hint for the sitelinks search engines show under the home page result.
        main = (context.get('menus') or {}).get('main') or []
        if main:
            graph.append({'@type': 'ItemList', 'name': 'Main navigation', 'itemListElement': [
                {'@type': 'SiteNavigationElement', 'position': i, 'name': str(it['label']), 'url': site_url + it['url']}
                for i, it in enumerate(main, start=1)]})
    plans = [p for p in (context.get('plans') or []) if p.shows_price]
    if plans:
        # Pricing page: only plans with a set price become offers (a custom quote has no price to state).
        graph.append({
            '@type': 'SoftwareApplication', 'name': 'ROInsight', 'applicationCategory': 'BusinessApplication',
            'operatingSystem': 'Web browser', 'publisher': {'@id': org_id},
            'offers': [{'@type': 'Offer', 'name': p.label, 'price': str(p.price), 'priceCurrency': p.currency,
                        'url': url, 'category': 'subscription' if p.period != 'once' else 'one-off'} for p in plans],
        })
    guide, report = context.get('guide'), context.get('report')
    if guide and report:
        # Report guide: an article about one report, written in English whatever the page language.
        graph.append({
            '@type': 'TechArticle', 'headline': title, 'description': description, 'inLanguage': 'en',
            'about': {'@type': 'Thing', 'name': str(report['name'])}, 'author': {'@id': org_id},
            'publisher': {'@id': org_id}, 'mainEntityOfPage': {'@id': url + '#webpage'},
            'audience': {'@type': 'Audience', 'audienceType': ', '.join(map(str, guide['who']))},
        })
    def place(o):
        address = {'@type': 'PostalAddress', 'addressLocality': o.city_text, 'addressCountry': o.country_text}
        if o.address_text:
            address['streetAddress'] = o.address_text
        return {'@type': 'Place', 'name': f'{o.city_text}, {o.country_text}', 'address': address}

    offices = context.get('offices') or []
    if offices:
        org['location'] = [place(o) for o in offices]
    job = context.get('job')
    if job is not None:
        # An open role (careers page): the fields search engines need for job listings.
        posting = {
            '@type': 'JobPosting', 'title': job.title_text, 'description': job.description_html,
            'datePosted': job.created_at.date().isoformat(), 'employmentType': job.SCHEMA_TYPES[job.employment_type],
            'hiringOrganization': {'@id': org_id}, 'directApply': True, 'url': url,
        }
        if job.closes_on:
            posting['validThrough'] = job.closes_on.isoformat()
        if job.office:
            posting['jobLocation'] = place(job.office)
        if job.workplace == 'remote':
            posting['jobLocationType'] = 'TELECOMMUTE'
        graph.append(posting)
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
        # A named person with a public profile is a Person; a team byline ("ROInsight team") is the organization.
        if post.author and post.author.linkedin_url:
            author = {'@type': 'Person', 'name': post.author.name, 'sameAs': [post.author.linkedin_url]}
            if post.author.role:
                author['jobTitle'] = post.author.role
        else:
            author = {'@id': org_id}
        article = {
            '@type': 'BlogPosting', 'headline': post.title, 'description': post.description, 'inLanguage': post.language,
            'datePublished': post.published_at.isoformat(), 'dateModified': post.updated_at.isoformat(),
            'author': author, 'publisher': {'@id': org_id}, 'mainEntityOfPage': {'@id': url + '#webpage'},
            'image': site_url + (post.cover.url if post.cover else static('img/og-default.png')),
            'keywords': post.tag_list, 'wordCount': len(post.body.split()), 'isPartOf': {'@id': web_id},
        }
        if post.category:
            article['articleSection'] = str(post.category.label)
        graph.append(article)
    return jsonld({'@context': 'https://schema.org', '@graph': graph})


@register.simple_tag
def demo(name):
    """Fictional figures for a product picture: {% demo 'dashboard' as d %}."""
    from apps.web.demo_data import ALL
    return ALL[name]()


@register.simple_tag
def post_cover(post):
    """Drawn cover chart for a post without a picture (apps/blog/covers.py): shape and numbers seeded by its slug."""
    from apps.blog.covers import cover_svg
    return cover_svg(getattr(post, 'slug', ''))
