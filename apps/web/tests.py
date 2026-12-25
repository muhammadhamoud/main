import io
import time
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail, signing
from django.core.cache import cache
from django.test import TestCase, TransactionTestCase, override_settings
from django.utils import timezone

from apps.blog.content import import_post
from apps.blog.models import Post
from apps.leads.models import Lead
from apps.web.models import Faq, Page, SeoOverride

POST_MD = """---
title: Test article
slug: test-article
description: A short description.
category: data
tags: one, two
date: 2026-01-05
status: published
---
## First
Body text.
"""


class PagesTests(TestCase):
    def test_every_page_in_every_language(self):
        import_post(POST_MD)
        Page.objects.create(slug='privacy', title='Privacy policy', body='Text')
        for prefix in ('', '/ar'):
            for path in ('/', '/platform/', '/reports/', '/solutions/', '/security/', '/demo/', '/contact/',
                         '/blog/', '/blog/category/data/', '/legal/privacy/'):
                with self.subTest(path=prefix + path):
                    self.assertEqual(self.client.get(prefix + path).status_code, 200)

    def test_rtl_and_hreflang(self):
        html = self.client.get('/ar/').content.decode()
        self.assertIn('dir="rtl"', html)
        self.assertIn('hreflang="en" href="https://roinsight.com/"', html)
        self.assertNotIn('hreflang="fr"', html)  # French is switched off
        self.assertIn('hreflang="x-default" href="https://roinsight.com/"', html)
        self.assertIn('<link rel="canonical" href="https://roinsight.com/ar/">', html)

    def test_structured_data_on_home(self):
        Faq.objects.create(page='home', question='Q?', answer='A.')
        html = self.client.get('/').content.decode()
        self.assertIn('"@type": "Organization"', html)
        self.assertIn('"@type": "SoftwareApplication"', html)
        self.assertIn('"@type": "FAQPage"', html)

    def test_seo_override_wins(self):
        SeoOverride.objects.create(path='/platform/', title='Custom title', description='Custom description')
        html = self.client.get('/platform/').content.decode()
        self.assertIn('<title>Custom title · ROInsight</title>', html)
        self.assertIn('content="Custom description"', html)

    def test_unknown_page_is_404(self):
        self.assertEqual(self.client.get('/no-such-page/').status_code, 404)
        self.assertEqual(self.client.get('/legal/none/').status_code, 404)


class SeoFilesTests(TestCase):
    def test_robots_allows_ai_crawlers_and_hides_admin(self):
        body = self.client.get('/robots.txt').content.decode()
        for agent in ('GPTBot', 'ClaudeBot', 'PerplexityBot', 'OAI-SearchBot'):
            self.assertIn(f'User-agent: {agent}', body)
        self.assertIn('Disallow: /manage/', body)
        self.assertIn('Sitemap: https://roinsight.com/sitemap.xml', body)

    def test_llms_txt_lists_posts(self):
        import_post(POST_MD)
        body = self.client.get('/llms.txt').content.decode()
        self.assertTrue(body.startswith('# ROInsight'))
        self.assertIn('[Test article](https://roinsight.com/blog/test-article/)', body)
        self.assertIn('Body text.', self.client.get('/llms-full.txt').content.decode())

    def test_sitemap_has_languages_and_posts(self):
        import_post(POST_MD)
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('https://roinsight.com/ar/platform/', body)
        self.assertIn('hreflang="ar"', body)
        self.assertNotIn('hreflang="fr"', body)
        self.assertIn('https://roinsight.com/blog/test-article/', body)

    def test_other_files(self):
        self.assertEqual(self.client.get('/site.webmanifest').status_code, 200)
        self.assertIn('Contact: mailto:', self.client.get('/.well-known/security.txt').content.decode())
        self.assertEqual(self.client.get('/healthz').json(), {'ok': True})
        md = self.client.get('/blog/test-article.md')
        self.assertEqual(md.status_code, 404)  # no post yet
        import_post(POST_MD)
        self.assertIn('# Test article', self.client.get('/blog/test-article.md').content.decode())


class BlogTests(TestCase):
    def test_import_is_idempotent_and_updates_on_change(self):
        _, r1 = import_post(POST_MD)
        _, r2 = import_post(POST_MD)
        _, r3 = import_post(POST_MD.replace('Body text.', 'New text.'))
        self.assertEqual((r1, r2, r3), ('created', 'unchanged', 'updated'))
        self.assertEqual(Post.objects.count(), 1)
        self.assertIn('New text.', Post.objects.get().body_html)

    def test_draft_hidden_from_visitors_shown_to_staff(self):
        import_post(POST_MD.replace('status: published', 'status: draft'))
        self.assertEqual(self.client.get('/blog/test-article/').status_code, 404)
        self.assertNotContains(self.client.get('/blog/'), 'Test article')
        staff = get_user_model().objects.create_user('s', password='x-very-long-1', is_staff=True)
        self.client.force_login(staff)
        r = self.client.get('/blog/test-article/')
        self.assertContains(r, 'not published yet')
        self.assertContains(r, 'noindex')

    def test_scheduled_post_waits(self):
        post, _ = import_post(POST_MD)
        post.published_at = timezone.now() + timezone.timedelta(days=2)
        post.save()
        self.assertEqual(self.client.get('/blog/test-article/').status_code, 404)

    def test_english_post_under_arabic_points_canonical_to_english(self):
        import_post(POST_MD)
        html = self.client.get('/ar/blog/test-article/').content.decode()
        self.assertIn('<link rel="canonical" href="https://roinsight.com/blog/test-article/">', html)
        self.assertContains(self.client.get('/ar/blog/'), 'Test article')  # listed until translated

    def test_translation_replaces_english_in_list_and_links(self):
        import_post(POST_MD)
        import_post(POST_MD.replace('title: Test article', 'title: مقال تجريبي'), language='ar')
        ar_list = self.client.get('/ar/blog/').content.decode()
        self.assertIn('مقال تجريبي', ar_list)
        self.assertNotIn('>Test article<', ar_list)
        html = self.client.get('/blog/test-article/').content.decode()
        self.assertIn('hreflang="ar" href="https://roinsight.com/ar/blog/test-article/"', html)


@override_settings(LEADS_NOTIFY=['sales@example.com'], TURNSTILE_SITE_KEY='', TURNSTILE_SECRET_KEY='')
class LeadTests(TestCase):
    def setUp(self):
        cache.clear()

    def _data(self, **extra):
        stamp = signing.dumps(int(time.time()) - 10, salt='leads.form')
        data = {'name': 'Rana', 'email': 'rana@example.com', 'company': 'Hotel', 'property_count': '2-10',
                'consent': 'on', 'stamp': stamp, 'website': '', 'utm_campaign': 'launch'}
        data.update(extra)
        return data

    def test_demo_request_is_saved_and_mailed(self):
        r = self.client.post('/demo/', self._data())
        self.assertRedirects(r, '/thanks/?kind=demo')
        lead = Lead.objects.get()
        self.assertEqual((lead.kind, lead.utm_campaign, lead.language), ('demo', 'launch', 'en'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('sales@example.com', mail.outbox[0].to)

    def test_room_count_is_optional_and_checked(self):
        self.client.post('/demo/', self._data(room_count='', email='a@example.com'))
        self.client.post('/demo/', self._data(room_count='250', email='b@example.com'))
        r = self.client.post('/demo/', self._data(room_count='0', email='c@example.com'))
        self.assertEqual(r.status_code, 200)  # rejected, form shown again
        rooms = dict(Lead.objects.values_list('email', 'room_count'))
        self.assertEqual(rooms, {'a@example.com': None, 'b@example.com': 250})
        self.assertIn('Rooms: 250', mail.outbox[-1].body)
        self.assertContains(self.client.get('/demo/'), 'Total number of rooms (optional)')
        self.assertContains(self.client.get('/ar/demo/'), 'إجمالي عدد الغرف (اختياري)')

    def test_language_is_recorded(self):
        self.client.post('/ar/contact/', self._data(message='مرحبا'))
        self.assertEqual(Lead.objects.get().language, 'ar')

    def test_honeypot_and_fast_submissions_are_dropped(self):
        self.client.post('/demo/', self._data(website='http://spam'))
        fast = signing.dumps(int(time.time()), salt='leads.form')
        self.client.post('/demo/', self._data(stamp=fast))
        self.client.post('/demo/', self._data(stamp='forged'))
        self.assertEqual(Lead.objects.count(), 0)

    def test_required_fields(self):
        r = self.client.post('/demo/', self._data(company='', consent=''))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Lead.objects.count(), 0)

    @override_settings(LEADS_RATE_LIMIT=2)
    def test_rate_limit(self):
        for _ in range(3):
            self.client.post('/demo/', self._data())
        self.assertEqual(Lead.objects.count(), 2)

    def test_mail_failure_keeps_the_lead(self):
        with mock.patch('apps.leads.notify.send_mail', side_effect=OSError('smtp down')):
            r = self.client.post('/demo/', self._data())
        self.assertEqual(r.status_code, 302)
        lead = Lead.objects.get()
        self.assertIsNone(lead.notified_at)
        self.assertIn('OSError: smtp down', lead.notify_error)

    def test_mail_result_recorded_and_resent(self):
        from io import StringIO
        from datetime import timedelta
        from django.core.management import call_command
        self.client.post('/demo/', self._data())
        lead = Lead.objects.get()
        self.assertIsNotNone(lead.notified_at)
        self.assertEqual(lead.notify_error, '')
        # a lead whose thread never sent: the command sends it once, and only once
        Lead.objects.update(notified_at=None, created_at=timezone.now() - timedelta(minutes=5))
        mail.outbox.clear()
        out = StringIO()
        call_command('send_lead_mails', stdout=out)
        self.assertIn('1 sent, 0 failed.', out.getvalue())
        self.assertEqual(len(mail.outbox), 1)
        call_command('send_lead_mails', stdout=StringIO())
        self.assertEqual(len(mail.outbox), 1)
        # admin action
        self.client.force_login(get_user_model().objects.create_superuser('boss', 'boss@example.com', 'x'))
        from django.conf import settings
        r = self.client.post(f'/{settings.ADMIN_PATH}leads/lead/', {'action': 'send_mail_again', '_selected_action': [lead.pk]}, follow=True)
        self.assertContains(r, '1 e-mail(s) sent.')
        self.assertEqual(len(mail.outbox), 2)


class NewPagesTests(TestCase):
    def test_every_new_page_in_every_language(self):
        from apps.web.catalog import GROUPS
        from apps.web.copy import FEATURES, SOLUTIONS
        paths = ['/integrations/', '/pricing/', '/data-we-collect/', '/about/']
        paths += [f'/platform/{f["slug"]}/' for f in FEATURES]
        paths += [f'/solutions/{s["slug"]}/' for s in SOLUTIONS]
        paths += [f'/reports/{g["slug"]}/' for g in GROUPS]
        for prefix in ('', '/ar'):
            for path in paths:
                with self.subTest(path=prefix + path):
                    self.assertEqual(self.client.get(prefix + path).status_code, 200)

    def test_every_report_has_a_complete_guide(self):
        from apps.web import catalog, guides
        self.assertEqual(guides.problems(), [])
        self.assertEqual(len(guides.all_pages()), catalog.report_count())

    def test_every_guide_page_renders(self):
        from apps.web import guides
        for area, report in guides.all_pages():
            with self.subTest(report=report):
                self.assertEqual(self.client.get(f'/reports/{area}/{report}/').status_code, 200)

    def test_guide_page_content_links_and_seo(self):
        url = '/reports/topline-financials/executive-revenue-summary/'
        html = self.client.get(url).content.decode()
        self.assertIn('Executive Summary <em>guide</em>', html)
        self.assertIn('Questions it answers', html)
        self.assertIn('RevPAR', html)  # measures glossary
        self.assertIn('href="/reports/topline-financials/daily-flash/"', html)  # related report
        self.assertIn('"@type": "BreadcrumbList"', html)
        self.assertIn('"@type": "FAQPage"', html)
        self.assertIn('"@type": "TechArticle"', html)
        self.assertIn('<title>Executive Summary report for hotels: how to read it</title>', html)
        self.assertIn(f'<link rel="canonical" href="https://roinsight.com{url}">', html)
        ar = self.client.get('/ar' + url).content.decode()
        self.assertIn(f'<link rel="canonical" href="https://roinsight.com{url}">', ar)  # English guide is canonical
        self.assertIn('هذا الدليل متاح باللغة الإنجليزية حاليًا.', ar)
        self.assertIn(url, self.client.get('/reports/topline-financials/').content.decode())  # area page links it
        self.assertIn(url, self.client.get('/reports/').content.decode())  # catalogue links it

    def test_every_report_has_an_animated_preview(self):
        from apps.web import catalog, guides
        from apps.web.guides.preview import build
        kinds = set()
        for g in catalog.GROUPS:
            for slug, name, _d in g['reports']:
                pv = build(slug, name, g['name'], guides.GUIDES[slug]['measures'])
                self.assertEqual(pv, build(slug, name, g['name'], guides.GUIDES[slug]['measures']))  # same every time
                kinds.add(pv['kind'])
        self.assertGreaterEqual(len(kinds), 10)
        html = self.client.get('/reports/booking-activity-patterns/booking-pickup/').content.decode()
        self.assertIn('class="frame pv pv-pickup', html)
        area = self.client.get('/reports/booking-activity-patterns/').content.decode()
        self.assertEqual(area.count('class="frame pv '), 6)  # one compact preview per report card

    def test_titles_are_unique_and_fit_search_results(self):
        """Each main page has its own title with search words in it, short enough not to be cut in results."""
        import re
        paths = ['/', '/platform/', '/reports/', '/solutions/', '/integrations/', '/pricing/', '/data-we-collect/',
                 '/security/', '/about/', '/careers/', '/blog/', '/demo/', '/reports/booking-activity-patterns/', '/ai/',
                 '/platform/presentations/', '/platform/meetings/', '/platform/strategy/']
        for lang in ('', '/ar'):
            titles = {}
            for p in paths:
                html = self.client.get(lang + p).content.decode()
                title = re.search(r'<title>(.*?)</title>', html).group(1)
                self.assertLessEqual(len(title), 66, f'{lang}{p}: {title}')
                self.assertGreater(len(title), 20, f'{lang}{p}: {title}')
                titles[title] = p
            self.assertEqual(len(titles), len(paths))

    def test_guide_slugs_must_match(self):
        self.assertEqual(self.client.get('/reports/topline-financials/nope/').status_code, 404)
        self.assertEqual(self.client.get('/reports/benchmarking/daily-flash/').status_code, 404)  # wrong area

    def test_guides_in_sitemap_and_llms(self):
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('https://roinsight.com/reports/forecasting-budget/forecast-accuracy/', body)
        self.assertNotIn('https://roinsight.com/ar/reports/forecasting-budget/forecast-accuracy/', body)
        self.assertIn('/reports/forecasting-budget/forecast-accuracy/', self.client.get('/llms.txt').content.decode())

    def test_unknown_slugs_are_404(self):
        for path in ('/platform/nope/', '/solutions/nope/', '/reports/nope/'):
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_report_area_lists_its_reports_and_faq(self):
        html = self.client.get('/reports/owner-reporting/').content.decode()
        self.assertIn('Owner Monthly Pack', html)
        self.assertIn('"@type": "FAQPage"', html)
        self.assertIn('"@type": "BreadcrumbList"', html)

    def test_pricing_shows_active_plans_only(self):
        from apps.web.models import Plan
        Plan.objects.create(slug='starter', name='Starter', order=1, features='Dashboard\nReports')
        Plan.objects.create(slug='hidden', name='Hidden plan', order=2, is_active=False)
        Plan.objects.create(slug='pro', name='Pro', name_ar='احترافي', order=3, price=99, currency='USD')
        html = self.client.get('/pricing/').content.decode()
        self.assertIn('Starter', html)
        self.assertIn('Dashboard', html)
        self.assertNotIn('Hidden plan', html)
        self.assertIn('احترافي', self.client.get('/ar/pricing/').content.decode())

    def test_only_quote_plans_say_talk_to_us(self):
        from django.core.exceptions import ValidationError
        from apps.web.models import Plan
        Plan.objects.create(slug='starter', name='Starter', order=1, price_note='Talk to us')  # fixed, no price yet
        Plan.objects.create(slug='essentials', name='Essentials', order=2, price=149, price_from=True,
                            price_unit='per property')
        Plan.objects.create(slug='enterprise', name='Enterprise', order=3, pricing='quote')
        html = self.client.get('/pricing/').content.decode()
        self.assertEqual(html.count('Talk to us'), 1)  # Enterprise only; the fixed plan's note is ignored
        self.assertIn('Starting at', html)
        self.assertIn('149', html)
        self.assertIn('per property', html)
        self.assertIn('ابتداءً من', self.client.get('/ar/pricing/').content.decode())
        # Only the plan with a set price becomes a schema.org offer.
        self.assertEqual(html.count('"@type": "Offer"'), 1)
        self.assertIn('"price": "149.00", "priceCurrency": "USD"', html)
        with self.assertRaises(ValidationError):
            Plan(slug='x', name='X', pricing='quote', price=10).full_clean()

    def test_faqs_do_not_fall_back_to_english(self):
        Faq.objects.create(page='pricing', question='English only question?', answer='A.')
        self.assertContains(self.client.get('/pricing/'), 'English only question?')
        self.assertNotContains(self.client.get('/ar/pricing/'), 'English only question?')

    def test_sitemap_has_new_pages(self):
        body = self.client.get('/sitemap.xml').content.decode()
        for path in ('/pricing/', '/integrations/', '/data-we-collect/', '/about/',
                     '/platform/ai-forecasting/', '/solutions/restaurants/', '/reports/owner-reporting/'):
            self.assertIn('https://roinsight.com' + path, body)

    def test_no_power_bi_wording(self):
        for path in ('/', '/platform/bi-reporting/', '/reports/', '/llms.txt'):
            self.assertNotIn('Power BI', self.client.get(path).content.decode())


class BlogCoverTests(TestCase):
    def test_cover_is_stable_per_slug_and_differs_between_posts(self):
        from apps.blog.covers import cover_svg
        self.assertEqual(cover_svg('pace-and-pickup'), cover_svg('pace-and-pickup'))
        self.assertNotEqual(cover_svg('pace-and-pickup'), cover_svg('like-for-like'))
        svg = cover_svg('owner-monthly-pack')
        self.assertTrue(svg.startswith('<svg') and svg.endswith('</svg>'))
        for colour in ('#E3A13A', '#F2C46D', '#0E4D64'):
            self.assertNotIn(colour, svg)


class SearchSignalsTests(TestCase):
    """Canonical and hreflang agree, titles fit results, thin pages stay out of the index, JSON-LD has no empty values."""

    def _head(self, path):
        import re
        html = self.client.get(path).content.decode()
        canonical = re.search(r'<link rel="canonical" href="([^"]+)"', html).group(1)
        hreflang = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', html))
        from html import unescape
        title = unescape(re.search(r'<title>(.*?)</title>', html).group(1))
        return html, canonical, hreflang, title

    def test_english_only_guide_lists_only_english_alternates(self):
        _html, canonical, hreflang, _t = self._head('/ar/reports/pricing-intelligence/smart-pricing/')
        self.assertEqual(canonical, 'https://roinsight.com/reports/pricing-intelligence/smart-pricing/')
        self.assertEqual(set(hreflang), {'en', 'x-default'})

    def test_untranslated_legal_page_points_at_english(self):
        Page.objects.create(language='en', slug='terms', title='Terms of use', description='The terms.', body='Text.')
        _html, canonical, hreflang, _t = self._head('/ar/legal/terms/')
        self.assertEqual(canonical, 'https://roinsight.com/legal/terms/')
        self.assertEqual(set(hreflang), {'en', 'x-default'})
        Page.objects.create(language='ar', slug='terms', title='شروط الاستخدام', description='الشروط.', body='نص.')
        _html, canonical, hreflang, _t = self._head('/ar/legal/terms/')
        self.assertEqual(canonical, 'https://roinsight.com/ar/legal/terms/')
        self.assertEqual(set(hreflang), {'en', 'ar', 'x-default'})

    def test_every_guide_title_fits_in_every_language(self):
        from apps.web import guides
        for lang in ('', '/ar'):
            for area, report in guides.all_pages():
                title = self._head(f'{lang}/reports/{area}/{report}/')[3]
                self.assertLessEqual(len(title), 60, title)

    def test_long_title_drops_the_brand(self):
        import_post(POST_MD.replace('title: Test article', 'title: ' + 'A very long headline about hotel revenue ' * 2)
                    .replace('slug: test-article', 'slug: long-one'), language='en')
        self.assertNotIn('· ROInsight', self._head('/blog/long-one/')[3])
        import_post(POST_MD.replace('title: Test article', 'title: ' + 'A very long headline about hotel revenue ' * 2
                                    + '\nseo_title: Short hotel revenue title').replace('slug: test-article', 'slug: long-two'), language='en')
        self.assertEqual(self._head('/blog/long-two/')[3], 'Short hotel revenue title · ROInsight')

    def test_empty_category_is_noindex_and_not_in_sitemap(self):
        from apps.blog.models import Category
        import_post(POST_MD, language='en')
        Category.objects.create(slug='empty', name='Empty')
        self.assertIn('noindex', self._head('/blog/category/empty/')[0].split('</head>')[0])
        self.assertIn('articles for hotel teams', self._head('/blog/category/data/')[3])
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('/blog/category/data/', body)
        self.assertNotIn('/blog/category/empty/', body)

    def test_team_byline_is_the_organization_and_no_empty_values(self):
        import json
        import re
        import_post(POST_MD.replace('category: data', 'category: data\nauthor: roinsight-team'), language='en')
        html = self.client.get('/blog/test-article/').content.decode()
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))['@graph']
        post = next(g for g in graph if g['@type'] == 'BlogPosting')
        self.assertEqual(post['author'], {'@id': 'https://roinsight.com/#organization'})
        for node in graph:
            self.assertFalse([k for k, v in node.items() if v in (None, '', [])], node['@type'])

    def test_html_is_compressed(self):
        response = self.client.get('/', HTTP_ACCEPT_ENCODING='gzip')
        self.assertEqual(response['Content-Encoding'], 'gzip')


GIF = (b'GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,'
       b'\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;')


class CompanySectionsTests(TestCase):
    """Team, offices and partners come from the admin and stay hidden while empty."""

    def setUp(self):
        import tempfile
        self.media = tempfile.mkdtemp()
        self.addCleanup(__import__('shutil').rmtree, self.media, True)

    def test_empty_sections_are_hidden(self):
        html = self.client.get('/about/').content.decode()
        for marker in ('id="team"', 'id="offices"', 'id="partners"'):
            self.assertNotIn(marker, html)
        self.assertNotIn('id="offices"', self.client.get('/contact/').content.decode())

    def test_team_offices_and_partners_show(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from apps.web.models import Office, Partner, TeamMember
        TeamMember.objects.create(name='Rana Haddad', role='Head of Revenue', role_ar='رئيسة الإيرادات',
                                  linkedin_url='https://www.linkedin.com/in/rana', email='rana@roinsight.com')
        TeamMember.objects.create(name='Hidden Person', role='X', is_active=False)
        Office.objects.create(city='Dubai', country='UAE', address='Business Bay', is_headquarters=True,
                              map_url='https://maps.example.com/dubai')
        with self.settings(MEDIA_ROOT=self.media):
            Partner.objects.create(name='Linked Partner', kind='systems', url='https://partner.example.com',
                                   logo=SimpleUploadedFile('a.gif', GIF, 'image/gif'))
            Partner.objects.create(name='Plain Hotel', kind='hotels', logo=SimpleUploadedFile('b.gif', GIF, 'image/gif'))
        html = self.client.get('/about/').content.decode()
        self.assertIn('Rana Haddad', html)
        self.assertIn('href="https://www.linkedin.com/in/rana"', html)
        self.assertIn('href="mailto:rana@roinsight.com"', html)
        self.assertNotIn('Hidden Person', html)
        self.assertIn('RH', html.replace('Rana Haddad', ''))  # initials stand in for the missing photo
        self.assertIn('Headquarters', html)
        self.assertIn('"@type": "Place"', html)
        self.assertIn('href="https://partner.example.com"', html)
        self.assertIn('alt="Plain Hotel"', html)
        # Systems and Hotels have partners, so only those two groups are shown; the hotel logo is not a link
        self.assertIn('Systems', html)
        self.assertNotIn('Booking engines', html)
        hotel = html[html.index('alt="Plain Hotel"') - 300:html.index('alt="Plain Hotel"')]
        self.assertNotIn('<a ', hotel.rsplit('<li>', 1)[-1])
        self.assertIn('رئيسة الإيرادات', self.client.get('/ar/about/').content.decode())
        self.assertIn('id="offices"', self.client.get('/contact/').content.decode())


@override_settings(LEADS_NOTIFY=[], TURNSTILE_SITE_KEY='', TURNSTILE_SECRET_KEY='')
class CareersTests(TestCase):
    def setUp(self):
        import shutil
        import tempfile
        cache.clear()
        self.private = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.private, True)
        override = override_settings(PRIVATE_MEDIA_ROOT=self.private)
        override.enable()
        self.addCleanup(override.disable)
        from apps.careers.models import JobOpening
        self.job = JobOpening.objects.create(slug='revenue-analyst', title='Revenue analyst', title_ar='محلل إيرادات',
                                             summary='Build reports.', description='## The role\nYou build reports.')

    def _data(self, resume=None, **extra):
        from django.core.files.uploadedfile import SimpleUploadedFile
        data = {'name': 'Sami', 'email': 'sami@example.com', 'consent': 'on', 'website': '',
                'stamp': signing.dumps(int(time.time()) - 10, salt='leads.form'),
                'resume': resume or SimpleUploadedFile('cv.pdf', b'%PDF-1.4 test', 'application/pdf')}
        data.update(extra)
        return data

    def test_pages_in_every_language(self):
        from apps.careers.models import JobOpening
        JobOpening.objects.create(slug='closed-role', title='Closed role', summary='x', description='x', is_open=False)
        JobOpening.objects.create(slug='expired-role', title='Expired role', summary='x', description='x',
                                  closes_on=timezone.localdate() - timezone.timedelta(days=1))
        for prefix in ('', '/ar'):
            html = self.client.get(prefix + '/careers/').content.decode()
            self.assertIn('/careers/revenue-analyst/', html)
            self.assertNotIn('Closed role', html)
            self.assertNotIn('Expired role', html)
            self.assertEqual(self.client.get(prefix + '/careers/revenue-analyst/').status_code, 200)
        self.assertEqual(self.client.get('/careers/closed-role/').status_code, 404)
        self.assertEqual(self.client.get('/careers/expired-role/').status_code, 404)
        self.assertContains(self.client.get('/ar/careers/revenue-analyst/'), 'محلل إيرادات')
        self.assertContains(self.client.get('/careers/revenue-analyst/'), '"@type": "JobPosting"')
        self.assertIn('https://roinsight.com/careers/revenue-analyst/', self.client.get('/sitemap.xml').content.decode())

    def test_no_open_roles_offers_open_application(self):
        self.job.delete()
        html = self.client.get('/careers/').content.decode()
        self.assertIn('No open positions right now.', html)
        self.assertIn('name="resume"', html)

    def test_application_is_saved_privately_and_mailed(self):
        import os
        r = self.client.post('/careers/revenue-analyst/', self._data())
        self.assertRedirects(r, '/careers/thanks/')
        from apps.careers.models import Application
        app = Application.objects.get()
        self.assertEqual((app.job, app.job_title, app.resume_name), (self.job, 'Revenue analyst', 'cv.pdf'))
        path = app.resume.path
        self.assertTrue(path.startswith(os.path.abspath(self.private)))
        self.assertTrue(os.path.exists(path))
        with self.assertRaises(ValueError):
            app.resume.url
        self.assertEqual(len(mail.outbox), 1)
        self.assertNotIn('%PDF', mail.outbox[0].body)
        self.assertEqual(mail.outbox[0].attachments, [])
        app.delete()
        self.assertFalse(os.path.exists(path))

    def test_open_application_has_no_job(self):
        self.client.post('/careers/', self._data())
        from apps.careers.models import Application
        self.assertEqual(Application.objects.get().job, None)

    def test_bad_files_are_refused(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from apps.careers.models import Application
        for f in (SimpleUploadedFile('cv.exe', b'MZ....', 'application/octet-stream'),
                  SimpleUploadedFile('cv.pdf', b'MZ not a pdf', 'application/pdf')):
            r = self.client.post('/careers/', self._data(resume=f))
            self.assertEqual(r.status_code, 200)
        with self.settings(CAREERS_MAX_RESUME_MB=0):
            self.client.post('/careers/', self._data())
        self.assertEqual(Application.objects.count(), 0)

    def test_resume_download_is_staff_only(self):
        self.client.post('/careers/', self._data())
        from apps.careers.models import Application
        url = f'/manage/careers/application/{Application.objects.get().pk}/resume/'
        self.assertEqual(self.client.get(url).status_code, 302)  # to the admin login
        user = get_user_model().objects.create_superuser('boss', 'boss@example.com', 'pw')
        self.client.force_login(user)
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertIn('attachment', r['Content-Disposition'])
        self.assertEqual(b''.join(r.streaming_content), b'%PDF-1.4 test')


class TurnstileTests(TestCase):
    def setUp(self):
        cache.clear()

    def _post(self, **extra):
        data = {'name': 'Rana', 'email': 'rana@example.com', 'message': 'Hello', 'consent': 'on', 'website': '',
                'stamp': signing.dumps(int(time.time()) - 10, salt='leads.form')}
        data.update(extra)
        return self.client.post('/contact/', data)

    @override_settings(TURNSTILE_SITE_KEY='', TURNSTILE_SECRET_KEY='')
    def test_off_without_keys(self):
        html = self.client.get('/contact/').content.decode()
        self.assertNotIn('data-turnstile', html)
        self.assertNotIn('Cloudflare', html)
        self._post()
        self.assertEqual(Lead.objects.count(), 1)

    @override_settings(TURNSTILE_SITE_KEY='site', TURNSTILE_SECRET_KEY='secret')
    def test_cloudflare_decides(self):
        import io
        import json
        html = self.client.get('/contact/').content.decode()
        self.assertIn('data-turnstile="site"', html)
        self.assertIn('data-turnstile-action="contact"', html)
        self.assertIn('data-turnstile-box', html)
        self.assertIn('Spam check by Cloudflare Turnstile.', html)
        self.assertNotIn('recaptcha', html.lower())

        def cloudflare(success, action='contact'):
            return mock.patch('apps.leads.turnstile.urllib.request.urlopen', return_value=io.BytesIO(
                json.dumps({'success': success, 'action': action, 'error-codes': [] if success else ['invalid-input-response']}).encode()))
        r = self._post()  # no token at all
        self.assertContains(r, 'We could not confirm that you are a person.')
        with cloudflare(False):
            self._post(**{'cf-turnstile-response': 't'})
        with cloudflare(True, action='demo'):   # a token made for another form
            self._post(**{'cf-turnstile-response': 't'})
        self.assertEqual(Lead.objects.count(), 0)
        with cloudflare(True) as call:
            self._post(**{'cf-turnstile-response': 't'})
        self.assertEqual(Lead.objects.count(), 1)
        url, body = call.call_args.args[:2]
        self.assertEqual(url, 'https://challenges.cloudflare.com/turnstile/v0/siteverify')
        self.assertIn(b'secret=secret', body)
        with mock.patch('apps.leads.turnstile.urllib.request.urlopen', side_effect=OSError('down')):
            self._post(**{'cf-turnstile-response': 't'}, email='b@example.com')
        self.assertEqual(Lead.objects.count(), 2)  # Cloudflare unreachable: accepted, other checks still apply

    @override_settings(TURNSTILE_SITE_KEY='site', TURNSTILE_SECRET_KEY='secret', LEADS_NOTIFY=['sales@example.com'])
    def test_second_click_with_used_token_gets_thanks(self):
        import io
        import json

        def cloudflare(body):
            return mock.patch('apps.leads.turnstile.urllib.request.urlopen',
                              side_effect=lambda *a, **k: io.BytesIO(json.dumps(body).encode()))
        with cloudflare({'success': True, 'action': 'contact'}):
            self.assertRedirects(self._post(**{'cf-turnstile-response': 't'}), '/thanks/', fetch_redirect_response=False)
        used = {'success': False, 'error-codes': ['timeout-or-duplicate']}
        with cloudflare(used):   # the same token again (double click): no error, no second lead or e-mail
            self.assertRedirects(self._post(**{'cf-turnstile-response': 't'}), '/thanks/', fetch_redirect_response=False)
        self.assertEqual(Lead.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)
        with cloudflare(used), mock.patch('apps.leads.views.time.sleep'):   # expired token, nothing saved for this address
            r = self._post(**{'cf-turnstile-response': 't'}, email='other@example.com')
        self.assertContains(r, 'We could not confirm that you are a person.')

    @override_settings(TURNSTILE_SITE_KEY='site', TURNSTILE_SECRET_KEY='secret')
    def test_demo_and_careers_forms_protected(self):
        self.assertIn('data-turnstile-action="demo"', self.client.get('/demo/').content.decode())
        self.assertIn('data-turnstile-action="apply"', self.client.get('/careers/').content.decode())


class FrenchOffTests(TestCase):
    """French is switched off for now: old /fr/ links move to English, French content stays out of the sitemap."""

    def test_french_urls_redirect_to_english(self):
        for old, new in (('/fr/', '/'), ('/fr', '/'), ('/fr/pricing/', '/pricing/'), ('/fr/blog/x/?utm_source=a', '/blog/x/?utm_source=a')):
            r = self.client.get(old)
            self.assertEqual((r.status_code, r['Location']), (301, new), old)

    def test_french_content_is_not_listed(self):
        import_post(POST_MD)
        Post.objects.filter(language='en').update(language='fr', slug='article-fr')
        Page.objects.create(language='fr', slug='terms', title="Conditions", body='Texte.')
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertNotIn('/fr/', body)
        html = self.client.get('/').content.decode()
        self.assertNotIn('Français', html)


class MysqlArabicRepairTests(TestCase):
    def test_utf8mb4_command_refuses_other_databases(self):
        from django.core.management import call_command
        from django.core.management.base import CommandError
        with self.assertRaises(CommandError):
            call_command('mysql_utf8mb4', stdout=__import__('io').StringIO())

    def test_fix_arabic_reloads_damaged_faqs_and_keeps_good_ones(self):
        from django.core.management import call_command
        from apps.web.faq_content import FAQS
        from apps.web.models import Faq
        Faq.objects.create(language='ar', page='home', question='???? ????', answer='????', order=10)
        Faq.objects.create(language='ar', page='about', question='سؤال كتبه المحرر', answer='جواب', order=10)
        call_command('seed_site', fix_arabic=True, stdout=__import__('io').StringIO())
        home = list(Faq.objects.filter(language='ar', page='home'))
        self.assertEqual(len(home), len(FAQS['ar']['home']))
        self.assertFalse(any('??' in f.question for f in home))
        self.assertEqual(list(Faq.objects.filter(language='ar', page='about').values_list('question', flat=True)),
                         ['سؤال كتبه المحرر'])


class LegalPagesTests(TestCase):
    def test_legal_name_is_set_by_default(self):
        from apps.web.models import SiteSettings
        self.assertEqual(SiteSettings.load().legal_name, 'ROI Technology LLC')
        self.assertIn('ROI Technology LLC', self.client.get('/').content.decode())

    def test_contact_details_by_default(self):
        from apps.web.models import SiteSettings
        s = SiteSettings.load()
        self.assertEqual((s.contact_email, s.phone, s.registration),
                         ('support@roinsight.com', '+971 50 325 0175', 'Trade licence No. 1208878'))
        home = self.client.get('/').content.decode()
        self.assertIn('href="tel:+971503250175"', home)
        self.assertIn('Wasl Port, Jumeirah Street, Dubai, United Arab Emirates', home)
        self.assertIn('Trade licence No. 1208878', home)
        self.assertIn('"telephone": "+971503250175"', home)
        self.assertIn('support@roinsight.com', self.client.get('/contact/').content.decode())
        self.assertEqual(s.sales_email, 'support@roinsight.com')
        self.assertNotIn('sales@roinsight.com', home)
        self.assertEqual(home.count('mailto:support@roinsight.com'), 1)

    def test_consultation_section_on_about_and_in_footer(self):
        about = self.client.get('/about/').content.decode()
        self.assertIn('id="consultation"', about)
        self.assertIn('Revenue management consultation.', about)
        self.assertIn('/about/#consultation', self.client.get('/').content.decode())
        self.assertIn('استشارات إدارة الإيرادات', self.client.get('/ar/about/').content.decode())

    def test_every_legal_page_renders_with_company_details_filled(self):
        from django.core.management import call_command
        from apps.web.models import SiteSettings
        call_command('import_content', stdout=__import__('io').StringIO())
        s = SiteSettings.load()
        s.legal_name, s.address = 'ROI Technology LLC', 'Business Bay, Dubai'
        s.save()
        for slug in ('privacy', 'cookies', 'terms', 'modern-slavery', 'accessibility', 'company'):
            html = self.client.get(f'/legal/{slug}/').content.decode()
            self.assertNotIn('[[', html, slug)
        company = self.client.get('/legal/company/').content.decode()
        self.assertIn('ROI Technology LLC', company)
        self.assertIn('Business Bay, Dubai', company)
        self.assertNotIn('[[', self.client.get('/llms-full.txt').content.decode())
        privacy = self.client.get('/legal/privacy/').content.decode()
        for words in ('GDPR', 'Federal Decree-Law No. 45 of 2021', '12 months', 'Cloudflare Turnstile'):
            self.assertIn(words, privacy)


class DemoFiguresTests(TestCase):
    """The product pictures use fictional data, but it must add up the way a revenue manager would check it."""

    def test_dashboard_kpis_agree(self):
        from apps.web.demo_data import dashboard
        k = {x['label']: x for x in dashboard()['kpis']}
        occ = float(k['Occupancy']['value'].rstrip('%')) / 100
        adr = float(k['ADR']['value'].replace(',', ''))
        self.assertEqual(k['RevPAR']['value'], f'{occ * adr:,.0f}')               # RevPAR = occupancy x ADR
        self.assertTrue(k['Room revenue']['value'].startswith('USD '))
        self.assertEqual([r[1] for r in k['Room revenue']['rows']], [r[1] for r in k['RevPAR']['rows']])

    def test_no_aed_in_pictures(self):
        import pathlib
        for path in pathlib.Path('templates/visuals').glob('*.html'):
            self.assertNotIn('AED', path.read_text(encoding='utf-8'), path.name)
        self.assertNotIn('AED', pathlib.Path('apps/web/demo_data.py').read_text(encoding='utf-8'))

    def test_stay_weekdays_match_the_calendar(self):
        from apps.web.demo_data import stay
        d = stay()
        days = {c['day']: i for row in d['weeks'] for i, c in enumerate(row) if c}
        names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for label, *_rest in d['nights']:
            name, day = label.split()
            self.assertEqual(names[days[int(day)]], name)

    def test_insights_page_and_post(self):
        from django.core.management import call_command
        call_command('import_content', stdout=__import__('io').StringIO())
        html = self.client.get('/platform/insights/').content.decode()
        self.assertIn('Which nights can take a higher rate?', html)
        self.assertIn('New: AI Agent', html)
        self.assertEqual(self.client.get('/ar/platform/insights/').status_code, 200)
        self.assertEqual(self.client.get('/blog/data-that-speaks/').status_code, 200)
        self.assertEqual(self.client.get('/ar/blog/data-that-speaks/').status_code, 200)
        self.assertIn('/platform/insights/', self.client.get('/sitemap.xml').content.decode())


NO_TRACKING = dict(GA4_MEASUREMENT_ID='', CLARITY_PROJECT_ID='', SEARCH_CONSOLE_VERIFICATION='', BING_VERIFICATION='',
                   PLAUSIBLE_DOMAIN='')


class TrackingTests(TestCase):
    """GA4, Clarity and search-engine codes come from .env; GA4/Clarity only behind the consent banner."""

    @override_settings(**NO_TRACKING)
    def test_nothing_without_ids(self):
        html = self.client.get('/').content.decode()
        for needle in ('analytics.js', 'data-consent', 'Cookie settings', 'googletagmanager', 'clarity.ms',
                       'google-site-verification', 'msvalidate.01', 'plausible.io'):
            self.assertNotIn(needle, html)
        self.assertNotIn('generate_lead', self.client.get('/thanks/?kind=demo').content.decode())

    @override_settings(**{**NO_TRACKING, 'GA4_MEASUREMENT_ID': 'G-TEST123', 'CLARITY_PROJECT_ID': 'clar1'})
    def test_ids_render_behind_consent(self):
        for path in ('/', '/ar/'):
            html = self.client.get(path).content.decode()
            self.assertIn('data-ga4="G-TEST123"', html)
            self.assertIn('data-clarity="clar1"', html)
            self.assertIn('data-consent hidden', html)
            self.assertIn('data-consent-open', html)
            # nothing from Google or Microsoft is in the page itself: analytics.js adds it after Accept
            self.assertNotIn('googletagmanager.com', html)
            self.assertNotIn('clarity.ms', html)
        self.assertIn("zyTrack('generate_lead', { form: 'demo' })", self.client.get('/thanks/?kind=demo').content.decode())
        self.assertIn("form: 'contact'", self.client.get('/thanks/').content.decode())

    @override_settings(**{**NO_TRACKING, 'SEARCH_CONSOLE_VERIFICATION': 'gsc-env', 'BING_VERIFICATION': 'bing-env'})
    def test_verification_from_env_wins(self):
        from apps.web.models import SiteSettings
        s = SiteSettings.load()
        s.google_site_verification, s.bing_site_verification = 'gsc-admin', 'bing-admin'
        s.save()
        html = self.client.get('/').content.decode()
        self.assertIn('name="google-site-verification" content="gsc-env"', html)
        self.assertIn('name="msvalidate.01" content="bing-env"', html)
        with self.settings(SEARCH_CONSOLE_VERIFICATION='', BING_VERIFICATION=''):
            html = self.client.get('/').content.decode()
            self.assertIn('content="gsc-admin"', html)
            self.assertIn('content="bing-admin"', html)


class StaticReferencesTests(TestCase):
    """Every file named in {% static %} or static('...') must exist. In production a missing one is a 500
    ("Missing staticfiles manifest entry"), as happened when img/og-default.png was deleted."""

    def test_every_static_reference_exists(self):
        import re
        from pathlib import Path
        from django.conf import settings
        from django.contrib.staticfiles import finders

        pattern = re.compile(r"""(?:{%\s*static\s+|\bstatic\()\s*['"]([^'"{}]+)['"]""")
        roots = [Path(settings.BASE_DIR) / 'templates', Path(settings.BASE_DIR) / 'apps']
        missing = []
        for root in roots:
            for path in root.rglob('*'):
                if path.suffix not in ('.html', '.py', '.txt', '.xml') or 'migrations' in path.parts:
                    continue
                for name in pattern.findall(path.read_text(encoding='utf-8', errors='ignore')):
                    if not finders.find(name):
                        missing.append(f'{path.relative_to(settings.BASE_DIR)}: {name}')
        self.assertEqual(missing, [])
        # base.html builds this one as a plain path, so the pattern above can't see it.
        self.assertTrue(finders.find('img/og-default.png'))


class AiPageTests(TestCase):
    def test_ai_page_in_both_languages(self):
        for prefix in ('', '/ar'):
            with self.subTest(prefix=prefix):
                html = self.client.get(prefix + '/ai/').content.decode()
                self.assertIn('How this was calculated', html)  # inside the English product picture
                for key in ('pace', 'segments', 'focus', 'forecast', 'month'):
                    self.assertIn(f'id="panel-ai-{key}"', html)
        self.assertContains(self.client.get('/ar/ai/'), 'وكيل الذكاء الاصطناعي')

    def test_ai_in_menus_sitemap_and_sitelinks_hint(self):
        home = self.client.get('/').content.decode()
        self.assertIn('href="/ai/"', home)
        self.assertIn('"url": "https://roinsight.com/ai/"', home)  # SiteNavigationElement
        self.assertIn('"alternateName": "roinsight.com"', home)
        self.assertIn('https://roinsight.com/ai/', self.client.get('/sitemap.xml').content.decode())

    def test_new_features_on_home_and_ai_no_longer_in_development(self):
        home = self.client.get('/').content.decode()
        for slug in ('presentations', 'meetings', 'strategy'):
            self.assertIn(f'href="/platform/{slug}/"', home)
        insights = self.client.get('/platform/insights/').content.decode()
        self.assertNotIn('in development', insights)
        self.assertIn('href="/ai/"', insights)

    def test_every_ai_answer_picture_renders_its_table_or_list(self):
        from django.template.loader import render_to_string
        for ex, marker in (('pace', '2,140'), ('segments', 'Leisure transient'), ('focus', 'Raise rates'),
                           ('forecast', '8,420'), ('month', 'Still to find')):
            with self.subTest(ex=ex):
                self.assertIn(marker, render_to_string('visuals/ai_chat.html', {'ex': ex}))

    def test_ai_page_says_data_does_not_train_the_ai(self):
        self.assertContains(self.client.get('/ai/'), 'Your data does not train the AI')
        self.assertContains(self.client.get('/ar/ai/'), 'لا تُستخدم في تدريب الذكاء الاصطناعي')

    def test_the_model_is_not_named_on_the_site(self):
        """The site says "AI Agent" (the owner's decision, 2026-12-19). robots.txt still names AI crawlers such as ClaudeBot."""
        from django.core.management import call_command
        call_command('import_content', stdout=__import__('io').StringIO())
        paths = ['/', '/ai/', '/platform/', '/platform/insights/', '/blog/new-ai-assistant-presentations-meetings/',
                 '/blog/data-that-speaks/', '/llms.txt']
        for prefix in ('', '/ar'):
            for path in paths:
                if prefix and path == '/llms.txt':
                    continue
                with self.subTest(path=prefix + path):
                    resp = self.client.get(prefix + path)
                    self.assertEqual(resp.status_code, 200)
                    html = resp.content.decode()
                    self.assertNotIn('Claude', html)
                    self.assertNotIn('Anthropic', html)
        self.assertContains(self.client.get('/ar/blog/new-ai-assistant-presentations-meetings/'), 'وكيل الذكاء الاصطناعي')


class AdminListTests(TestCase):
    def test_no_date_hierarchy_and_lists_open(self):
        """date_hierarchy needs MySQL time zone tables, which cPanel doesn't have: the list then fails with a 500."""
        from django.conf import settings
        from django.contrib import admin
        for model, model_admin in admin.site._registry.items():
            self.assertIsNone(model_admin.date_hierarchy, f'{model.__name__}Admin uses date_hierarchy')
        Lead.objects.create(name='Rana', email='rana@example.com')
        self.client.force_login(get_user_model().objects.create_superuser('boss', 'boss@example.com', 'x'))
        for url in ('leads/lead/', 'careers/application/', 'blog/post/'):
            self.assertEqual(self.client.get(f'/{settings.ADMIN_PATH}{url}').status_code, 200, url)


@override_settings(LEADS_MAIL_IN_BACKGROUND=True, LEADS_NOTIFY=['sales@example.com'],
                   TURNSTILE_SITE_KEY='', TURNSTILE_SECRET_KEY='')
class BackgroundMailTests(TransactionTestCase):
    """Real commits, as on the server: the thread sends the e-mail and records the result on the lead."""
    def test_mail_sent_in_background_thread(self):
        import threading
        from apps.leads import background
        cache.clear()
        threads, real_run = [], background.run
        data = {'name': 'Rana', 'email': 'rana@example.com', 'message': 'Hello', 'consent': 'on', 'website': '',
                'stamp': signing.dumps(int(time.time()) - 10, salt='leads.form')}
        with mock.patch('apps.leads.notify.background.run', side_effect=lambda *a, **k: threads.append(real_run(*a, **k))):
            self.client.post('/contact/', data)
        self.assertEqual(Lead.objects.count(), 1)   # saved in the request
        self.assertIsInstance(threads[0], threading.Thread)
        threads[0].join(5)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Contact message from Rana', mail.outbox[0].body)
        self.assertIsNotNone(Lead.objects.get().notified_at)

    def test_no_thread_allowed_sends_in_the_request(self):
        from apps.leads import background
        done = []
        with mock.patch('apps.leads.background.threading.Thread.start', side_effect=RuntimeError("can't start new thread")):
            self.assertIsNone(background.run('x', done.append, 1))
        self.assertEqual(done, [1])


class NoGuestDetailTests(TestCase):
    def test_reports_show_booking_insights_not_reservations(self):
        """The site never shows single reservations: no confirmation numbers or guest names, only totals."""
        for lang in ('', '/ar'):
            html = self.client.get(f'{lang}/reports/').content.decode()
            self.assertIn('Booking Insights', html)
            for words in ('Reservation Detail', '<th>Conf.</th>', '<th>Guest</th>', '48213'):
                self.assertNotIn(words, html)


class AnalysisPagesTests(TestCase):
    """/analysis/: the portal's analyses with worked examples (apps/web/analyses.py), and the four plans on /pricing/."""

    def test_content_is_complete(self):
        from apps.web import analyses
        self.assertEqual(analyses.problems(), [])
        self.assertEqual(len({a['slug'] for a in analyses.ANALYSES}), len(analyses.ANALYSES))
        for a in analyses.ANALYSES:
            with self.subTest(a=a['slug']):
                self.assertLessEqual(len(a['title']), 60)
                self.assertLessEqual(len(a['description']), 200)
                self.assertGreaterEqual(len(a['questions']), 4)
                self.assertGreaterEqual(len(a['example']['paragraphs']), 2)
                self.assertTrue(a['example']['actions'] and a['views'] and a['measures'] and a['faqs'])

    def test_every_analysis_page_in_both_languages(self):
        from apps.web import analyses
        for prefix in ('', '/ar'):
            self.assertEqual(self.client.get(f'{prefix}/analysis/').status_code, 200)
            for a in analyses.ANALYSES:
                with self.subTest(path=f"{prefix}/analysis/{a['slug']}/"):
                    r = self.client.get(f"{prefix}/analysis/{a['slug']}/")
                    self.assertEqual(r.status_code, 200)
                    if not prefix:
                        self.assertContains(r, a['example']['title'])
                    self.assertContains(r, '"@type": "FAQPage"')
        from apps.web.analyses_ar import AR
        ar = self.client.get('/ar/analysis/cancellations/').content.decode()
        self.assertIn('<link rel="canonical" href="https://roinsight.com/ar/analysis/cancellations/">', ar)
        self.assertIn(AR['cancellations']['example']['title'], ar)
        self.assertIn(AR['cancellations']['questions'][0], ar)
        self.assertIn('ماذا فعل الفريق بعدها', ar)
        self.assertNotIn('What the team did next', ar)
        self.assertIn('lang="en"', ar)  # the picture stays in English
        self.assertEqual(self.client.get('/analysis/nope/').status_code, 404)

    def test_menus_home_sitemap_and_llms(self):
        home = self.client.get('/').content.decode()
        self.assertIn('href="/analysis/"', home)
        self.assertIn('href="/analysis/groups-blocks/"', home)  # mega menu and showcase
        self.assertIn('id="showp-cancellations"', home)
        sitemap = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('https://roinsight.com/analysis/', sitemap)
        self.assertIn('https://roinsight.com/analysis/events-catering/', sitemap)
        self.assertIn('https://roinsight.com/ar/analysis/events-catering/', sitemap)
        self.assertIn('/analysis/ancillary-packages/', self.client.get('/llms.txt').content.decode())
        self.assertIn('Break-even rate', self.client.get('/llms-full.txt').content.decode())

    def test_pictures_show_totals_only(self):
        from apps.web import analyses
        html = ''.join(self.client.get(f"/analysis/{a['slug']}/").content.decode() for a in analyses.ANALYSES)
        for word in ('Confirmation', 'Conf. no', 'Guest name', 'Mr.', 'Mrs.'):
            self.assertNotIn(word, html)
        self.assertNotIn('Power BI', html)

    def test_four_plans_and_the_comparison_table(self):
        from django.core.management import call_command
        from apps.web.models import Plan
        Plan.objects.create(slug='starter', name='Old name', order=1, price=99, currency='EUR', price_unit='per property')
        call_command('seed_site', '--refresh-plans', stdout=io.StringIO())
        plans = list(Plan.objects.order_by('order'))
        self.assertEqual([p.slug for p in plans], ['starter', 'essentials', 'professional', 'enterprise'])
        starter = plans[0]
        self.assertEqual((starter.name, starter.price, starter.currency, starter.price_unit), ('Starter', 99, 'EUR', 'per property'))
        self.assertTrue(Plan.objects.get(slug='professional').highlighted)
        html = self.client.get('/pricing/').content.decode()
        self.assertIn('id="compare"', html)
        self.assertIn('Add-on', html)
        self.assertIn('Recommended', html)
        self.assertNotIn('Most popular', html)
        self.assertIn('Cancellations &amp; No-Shows, with cancellation forecast', html)
        self.assertIn('قارن بين الخطط', self.client.get('/ar/pricing/').content.decode())

    def test_comparison_table_hidden_without_known_plans(self):
        from apps.web.models import Plan
        Plan.objects.create(slug='custom', name='Custom', order=1)
        self.assertNotContains(self.client.get('/pricing/'), 'id="compare"')
