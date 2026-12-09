import time
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail, signing
from django.core.cache import cache
from django.test import TestCase, override_settings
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
        for prefix in ('', '/ar', '/fr'):
            for path in ('/', '/platform/', '/reports/', '/solutions/', '/security/', '/demo/', '/contact/',
                         '/blog/', '/blog/category/data/', '/legal/privacy/'):
                with self.subTest(path=prefix + path):
                    self.assertEqual(self.client.get(prefix + path).status_code, 200)

    def test_rtl_and_hreflang(self):
        html = self.client.get('/ar/').content.decode()
        self.assertIn('dir="rtl"', html)
        self.assertIn('hreflang="fr" href="https://zyenth.com/fr/"', html)
        self.assertIn('hreflang="x-default" href="https://zyenth.com/"', html)
        self.assertIn('<link rel="canonical" href="https://zyenth.com/ar/">', html)

    def test_structured_data_on_home(self):
        Faq.objects.create(page='home', question='Q?', answer='A.')
        html = self.client.get('/').content.decode()
        self.assertIn('"@type": "Organization"', html)
        self.assertIn('"@type": "SoftwareApplication"', html)
        self.assertIn('"@type": "FAQPage"', html)

    def test_seo_override_wins(self):
        SeoOverride.objects.create(path='/platform/', title='Custom title', description='Custom description')
        html = self.client.get('/platform/').content.decode()
        self.assertIn('<title>Custom title · Zyenth</title>', html)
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
        self.assertIn('Sitemap: https://zyenth.com/sitemap.xml', body)

    def test_llms_txt_lists_posts(self):
        import_post(POST_MD)
        body = self.client.get('/llms.txt').content.decode()
        self.assertTrue(body.startswith('# Zyenth'))
        self.assertIn('[Test article](https://zyenth.com/blog/test-article/)', body)
        self.assertIn('Body text.', self.client.get('/llms-full.txt').content.decode())

    def test_sitemap_has_languages_and_posts(self):
        import_post(POST_MD)
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('https://zyenth.com/ar/platform/', body)
        self.assertIn('hreflang="fr"', body)
        self.assertIn('https://zyenth.com/blog/test-article/', body)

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
        self.assertIn('<link rel="canonical" href="https://zyenth.com/blog/test-article/">', html)
        self.assertContains(self.client.get('/ar/blog/'), 'Test article')  # listed until translated

    def test_translation_replaces_english_in_list_and_links(self):
        import_post(POST_MD)
        import_post(POST_MD.replace('title: Test article', 'title: مقال تجريبي'), language='ar')
        ar_list = self.client.get('/ar/blog/').content.decode()
        self.assertIn('مقال تجريبي', ar_list)
        self.assertNotIn('>Test article<', ar_list)
        html = self.client.get('/blog/test-article/').content.decode()
        self.assertIn('hreflang="ar" href="https://zyenth.com/ar/blog/test-article/"', html)


@override_settings(LEADS_NOTIFY=['sales@example.com'])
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
        self.client.post('/fr/contact/', self._data(message='Bonjour'))
        self.assertEqual(Lead.objects.get().language, 'fr')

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
        with mock.patch('apps.leads.views.send_mail', side_effect=OSError('smtp down')):
            r = self.client.post('/demo/', self._data())
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Lead.objects.count(), 1)


class NewPagesTests(TestCase):
    def test_every_new_page_in_every_language(self):
        from apps.web.catalog import GROUPS
        from apps.web.copy import FEATURES, SOLUTIONS
        paths = ['/integrations/', '/pricing/', '/data-we-collect/', '/about/']
        paths += [f'/platform/{f["slug"]}/' for f in FEATURES]
        paths += [f'/solutions/{s["slug"]}/' for s in SOLUTIONS]
        paths += [f'/reports/{g["slug"]}/' for g in GROUPS]
        for prefix in ('', '/ar', '/fr'):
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
        self.assertIn(f'<link rel="canonical" href="https://zyenth.com{url}">', html)
        ar = self.client.get('/ar' + url).content.decode()
        self.assertIn(f'<link rel="canonical" href="https://zyenth.com{url}">', ar)  # English guide is canonical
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

    def test_guide_slugs_must_match(self):
        self.assertEqual(self.client.get('/reports/topline-financials/nope/').status_code, 404)
        self.assertEqual(self.client.get('/reports/benchmarking/daily-flash/').status_code, 404)  # wrong area

    def test_guides_in_sitemap_and_llms(self):
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('https://zyenth.com/reports/forecasting-budget/forecast-accuracy/', body)
        self.assertNotIn('https://zyenth.com/ar/reports/forecasting-budget/forecast-accuracy/', body)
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
            self.assertIn('https://zyenth.com' + path, body)

    def test_no_power_bi_wording(self):
        for path in ('/', '/platform/bi-reporting/', '/reports/', '/llms.txt'):
            self.assertNotIn('Power BI', self.client.get(path).content.decode())
