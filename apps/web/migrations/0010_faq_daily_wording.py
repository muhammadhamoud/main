from django.db import migrations

from apps.web.faq_changes_2026_12_13 import CHANGES


def forward(apps, schema_editor):
    # Only answers that still have the seeded text change; an answer edited in the admin is left alone.
    Faq = apps.get_model('web', 'Faq')
    for page, lang, old, new in CHANGES:
        Faq.objects.filter(page=page, language=lang, answer=old).update(answer=new)


def backward(apps, schema_editor):
    Faq = apps.get_model('web', 'Faq')
    for page, lang, old, new in CHANGES:
        Faq.objects.filter(page=page, language=lang, answer=new).update(answer=old)


class Migration(migrations.Migration):
    dependencies = [('web', '0009_faq_about_answer')]
    operations = [migrations.RunPython(forward, backward)]
