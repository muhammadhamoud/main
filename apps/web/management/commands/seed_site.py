"""First-run content that lives in the database: blog category names in three languages, the default author, and
the FAQs of every page and the four starting pricing plans. Safe to run again: it only adds what is missing and never
overwrites edits made in the admin. `--refresh-plans` rewrites the plans' names, taglines and features (never their
prices). `--refresh-faqs` replaces all FAQs with the ones in apps/web/faq_content.py.
`--fix-arabic` repairs Arabic text that a latin1 MySQL database turned into "????" (run after mysql_utf8mb4)."""
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand

from apps.blog.models import Author, Category
from apps.web.faq_content import FAQS, PLAN_TEXT_FIELDS, PLANS
from apps.web.models import Faq, Plan, SiteSettings

CATEGORIES = [
    ('revenue-management', 'Revenue management', 'إدارة الإيرادات', 'Revenue management', 10),
    ('data', 'Hotel data', 'بيانات الفنادق', 'Données hôtelières', 20),
    ('pms', 'PMS', 'أنظمة إدارة الفنادق', 'PMS', 30),
    ('product', 'Product news', 'أخبار المنتج', 'Nouveautés', 40),
]


def has_arabic(text):
    return any('\u0600' <= ch <= '\u06ff' for ch in text or '')


class Command(BaseCommand):
    help = 'Add first-run content (categories, author, FAQs) and import content/ Markdown. Never overwrites admin edits.'

    def add_arguments(self, parser):
        parser.add_argument('--refresh-faqs', action='store_true',
                            help='Delete every FAQ and load the ones in apps/web/faq_content.py (loses admin edits to FAQs).')
        parser.add_argument('--refresh-faq-page', action='append', default=[], metavar='PAGE',
                            help='Reload the FAQs of one page (e.g. pricing) from faq_content.py; repeat for more pages. '
                                 'Loses admin edits to that page\'s FAQs only.')
        parser.add_argument('--refresh-plans', action='store_true',
                            help='Rewrite the names, taglines, features and order of the plans in faq_content.PLANS '
                                 '(adds missing ones). Prices, currency, period and units are kept.')
        parser.add_argument('--fix-arabic', action='store_true',
                            help='Reload Arabic FAQs and category names that hold no Arabic letters (e.g. "????" '
                                 'left by a latin1 MySQL database). Arabic text that is fine is kept.')

    def handle(self, *args, **opts):
        if opts['refresh_faqs']:
            deleted, _x = Faq.objects.all().delete()
            self.stdout.write(f'FAQs deleted: {deleted}')
        if opts['refresh_faq_page']:
            deleted, _x = Faq.objects.filter(page__in=opts['refresh_faq_page']).delete()
            self.stdout.write(f"FAQs deleted on {', '.join(opts['refresh_faq_page'])}: {deleted}")
        if opts['fix_arabic']:
            # A page with any damaged Arabic FAQ loses all its Arabic FAQs, so the loop below reloads it whole and in order.
            pages = {f.page for f in Faq.objects.filter(language='ar') if not has_arabic(f.question)}
            removed, _x = Faq.objects.filter(language='ar', page__in=pages).delete()
            self.stdout.write(f'Arabic FAQs reloaded on {len(pages)} pages ({removed} damaged or partial rows removed)')
        plans = refreshed = 0
        for row in PLANS:
            plan, created = Plan.objects.get_or_create(slug=row['slug'], defaults={k: v for k, v in row.items() if k != 'slug'})
            plans += created
            if opts['refresh_plans'] and not created:
                for field in PLAN_TEXT_FIELDS:
                    setattr(plan, field, row.get(field, Plan._meta.get_field(field).get_default()))
                if plan.pricing == 'quote':
                    plan.price = None
                plan.save()
                refreshed += 1
        self.stdout.write(f'Plans added: {plans}' + (f', refreshed: {refreshed}' if opts['refresh_plans'] else ''))
        SiteSettings.load()
        for slug, en, ar, fr, order in CATEGORIES:
            cat, created = Category.objects.get_or_create(slug=slug, defaults={'name': en, 'order': order})
            if not created:
                # A category made by the importer has a placeholder name: fill in what is still empty.
                changed = False
                if not cat.name_ar or (opts['fix_arabic'] and not has_arabic(cat.name_ar)):
                    cat.name_ar, changed = ar, True
                if not cat.name_fr:
                    cat.name_fr, changed = fr, True
                if cat.name == slug.replace('-', ' ').capitalize():
                    cat.name, changed = en, True
                if changed:
                    cat.order = order
                    cat.save()
            else:
                cat.name_ar, cat.name_fr = ar, fr
                cat.save()
        author, _ = Author.objects.get_or_create(slug='roinsight-team', defaults={'name': 'ROInsight team'})
        if author.name == 'ROInsight Team':
            author.name = 'ROInsight team'
            author.save()
        if not author.role:
            author.role = 'Revenue and data'
            author.save()
        added = 0
        active = {code for code, _n in settings.LANGUAGES}
        for lang, pages in FAQS.items():
            if lang not in active:
                continue
            for page, rows in pages.items():
                if Faq.objects.filter(language=lang, page=page).exists():
                    continue
                for i, (q, a) in enumerate(rows, start=1):
                    Faq.objects.create(language=lang, page=page, question=q, answer=a, order=i * 10)
                    added += 1
        self.stdout.write(f'FAQs added: {added}')
        call_command('import_content', stdout=self.stdout)
