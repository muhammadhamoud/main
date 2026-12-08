"""First-run content that lives in the database: blog category names in three languages, the default author, and
the FAQs. Safe to run again: it only adds what is missing and never overwrites edits made in the admin."""
from django.core.management import call_command
from django.core.management.base import BaseCommand

from apps.blog.models import Author, Category
from apps.web.models import Faq, SiteSettings

CATEGORIES = [
    ('revenue-management', 'Revenue management', 'إدارة الإيرادات', 'Revenue management', 10),
    ('data', 'Hotel data', 'بيانات الفنادق', 'Données hôtelières', 20),
    ('opera', 'Opera PMS', 'نظام Opera', 'Opera PMS', 30),
    ('product', 'Product news', 'أخبار المنتج', 'Nouveautés', 40),
]

FAQS = {
    'en': {
        'home': [
            ('Do we need to change anything in Opera?', 'No. A scheduled query in your Opera database writes one file a day. Nothing is installed in Opera and nothing is written back to it.'),
            ('Which Opera versions do you support?', 'Opera V5 and Opera Cloud with database access for the daily extract. Tell us your version when you book a demo.'),
            ('How long does it take to go live?', 'It depends mostly on deploying the extract and mapping your codes. For a single hotel that is usually a matter of weeks, not months.'),
            ('Do our users need Power BI licences?', 'No. Reports are embedded in the Zyenth app, so viewers sign in to Zyenth only.'),
            ('Can we see our own data before deciding?', 'Yes. After the demo we can agree a trial on your own extract.'),
        ],
        'platform': [
            ('How fresh is the data?', 'Each property\'s file is loaded every day after the night audit, so reports include yesterday by the morning.'),
            ('Can we add our own reports?', 'Yes. Report groups can be built for you and subscribed to the properties that need them.'),
            ('Can we export?', 'Mappings, budgets, forecasts and property setup go in and out as Excel workbooks.'),
        ],
        'security': [
            ('Do you connect to our Opera database?', 'No. We only read the file your Opera database exports to an SFTP folder.'),
            ('Who can see our hotels?', 'Only users you grant access to, for the properties you choose. Our site team can see everything to support you.'),
            ('Can you remove guest data from the extract?', 'Yes. The extract is defined field by field, and fields you don\'t want shared can be removed before go-live.'),
        ],
        'demo': [
            ('What happens in the demo?', 'A 30-minute call: the dashboard and reports with sample data, then your questions about setup.'),
            ('Is there any obligation?', 'None. If it isn\'t a fit, we will say so.'),
        ],
    },
    'ar': {
        'home': [
            ('هل نحتاج إلى تغيير أي شيء في Opera؟', 'لا. استعلام مجدول في قاعدة بيانات Opera يكتب ملفًا واحدًا يوميًا. لا يُثبَّت أي شيء في Opera ولا يُكتب فيه أي شيء.'),
            ('ما إصدارات Opera المدعومة؟', 'Opera V5 وOpera Cloud مع إمكانية الوصول إلى قاعدة البيانات للاستخراج اليومي. أخبرنا بإصدارك عند حجز العرض.'),
            ('كم يستغرق التشغيل؟', 'يعتمد ذلك أساسًا على تثبيت الاستخراج وربط الرموز. لفندق واحد يستغرق الأمر عادةً أسابيع لا أشهرًا.'),
            ('هل يحتاج مستخدمونا إلى تراخيص Power BI؟', 'لا. التقارير مدمجة في تطبيق Zyenth، فيكفي تسجيل الدخول إلى Zyenth.'),
            ('هل يمكننا رؤية بياناتنا قبل اتخاذ القرار؟', 'نعم. بعد العرض يمكننا الاتفاق على تجربة باستخدام بياناتكم.'),
        ],
        'security': [
            ('هل تتصلون بقاعدة بيانات Opera لدينا؟', 'لا. نقرأ فقط الملف الذي تصدّره قاعدة بيانات Opera إلى مجلد SFTP.'),
            ('من يمكنه رؤية فنادقنا؟', 'المستخدمون الذين تمنحونهم الصلاحية فقط، وللفنادق التي تختارونها.'),
        ],
        'demo': [
            ('ماذا يحدث في العرض؟', 'مكالمة مدتها 30 دقيقة: لوحة المتابعة والتقارير ببيانات تجريبية، ثم أسئلتكم عن الإعداد.'),
            ('هل هناك أي التزام؟', 'لا. وإذا لم يكن مناسبًا لكم فسنخبركم بذلك.'),
        ],
    },
    'fr': {
        'home': [
            ('Faut-il modifier quelque chose dans Opera ?', 'Non. Une requête planifiée dans votre base Opera écrit un fichier par jour. Rien n\'est installé dans Opera et rien n\'y est écrit.'),
            ('Quelles versions d\'Opera sont prises en charge ?', 'Opera V5 et Opera Cloud avec un accès à la base pour l\'extraction quotidienne. Indiquez votre version en réservant la démo.'),
            ('Combien de temps pour démarrer ?', 'Cela dépend surtout du déploiement de l\'extraction et du mapping de vos codes. Pour un hôtel, c\'est en général une affaire de semaines.'),
            ('Nos utilisateurs ont-ils besoin d\'une licence Power BI ?', 'Non. Les rapports sont intégrés à l\'application Zyenth.'),
            ('Peut-on voir nos propres données avant de décider ?', 'Oui. Après la démo, nous pouvons convenir d\'un essai sur votre extraction.'),
        ],
        'security': [
            ('Vous connectez-vous à notre base Opera ?', 'Non. Nous lisons uniquement le fichier que votre base Opera exporte vers un dossier SFTP.'),
            ('Qui peut voir nos hôtels ?', 'Uniquement les utilisateurs que vous autorisez, pour les établissements choisis.'),
        ],
        'demo': [
            ('Que se passe-t-il pendant la démo ?', 'Un appel de 30 minutes : tableau de bord et rapports sur des données d\'exemple, puis vos questions.'),
            ('Y a-t-il un engagement ?', 'Aucun. Si ce n\'est pas adapté, nous vous le dirons.'),
        ],
    },
}


class Command(BaseCommand):
    help = 'Add first-run content (categories, author, FAQs) and import content/ Markdown. Never overwrites admin edits.'

    def handle(self, *args, **opts):
        SiteSettings.load()
        for slug, en, ar, fr, order in CATEGORIES:
            cat, created = Category.objects.get_or_create(slug=slug, defaults={'name': en, 'order': order})
            if not created:
                # A category made by the importer has a placeholder name: fill in what is still empty.
                changed = False
                if not cat.name_ar:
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
        author, _ = Author.objects.get_or_create(slug='zyenth-team', defaults={'name': 'Zyenth team'})
        if author.name == 'Zyenth Team':
            author.name = 'Zyenth team'
            author.save()
        if not author.role:
            author.role = 'Revenue and data'
            author.save()
        added = 0
        for lang, pages in FAQS.items():
            for page, rows in pages.items():
                if Faq.objects.filter(language=lang, page=page).exists():
                    continue
                for i, (q, a) in enumerate(rows, start=1):
                    Faq.objects.create(language=lang, page=page, question=q, answer=a, order=i * 10)
                    added += 1
        self.stdout.write(f'FAQs added: {added}')
        call_command('import_content', stdout=self.stdout)
