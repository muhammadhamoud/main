from django.db import migrations

# The English pricing page has a fourth FAQ ("How is the price worked out?"); Arabic and French had only three.
ADD = {
    'ar': ('كيف يُحتسب السعر؟',
           'لخطتَي Starter وEssentials سعر محدد. أما Enterprise فيُسعَّر حسب العقارات ومصادر البيانات ومجالات التقارير التي تحتاجها.'),
    'fr': ('Comment le prix est-il calculé ?',
           "Starter et Essentials ont un prix fixe. Enterprise fait l'objet d'un devis selon les établissements, "
           "les flux de données et les domaines de rapports dont vous avez besoin."),
}


def forward(apps, schema_editor):
    """Only where the pricing FAQs were already seeded in that language, and only if the question is missing:
    a fresh database gets all four from seed_site, which skips a language/page that already has FAQs."""
    Faq = apps.get_model('web', 'Faq')
    for lang, (question, answer) in ADD.items():
        rows = Faq.objects.filter(language=lang, page='pricing')
        if rows.exists() and not rows.filter(question=question).exists():
            Faq.objects.create(language=lang, page='pricing', question=question, answer=answer, order=40)


class Migration(migrations.Migration):

    dependencies = [
        ("web", "0003_plan_pricing"),
    ]

    operations = [
        migrations.RunPython(forward, migrations.RunPython.noop),
    ]
