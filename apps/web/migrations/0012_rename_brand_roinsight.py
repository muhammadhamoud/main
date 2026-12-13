"""Brand rename (2026-12-14): Zyenth -> ROInsight, zyenth.com -> roinsight.com.

Rewrites the brand name and domain in stored site content: settings, FAQs, legal pages,
SEO overrides, plans, team, offices, partners, blog posts, authors and job openings.
Leads and applications are people's own submissions and are left as they were sent.
"""
from django.db import migrations, models

REPLACE = [
    ('zyenth.com', 'roinsight.com'),
    ('zyenth-team', 'roinsight-team'),
    ('Zyenth', 'ROInsight'),
    ('ZYENTH', 'ROINSIGHT'),
]

MODELS = [
    ('web', 'SiteSettings'), ('web', 'Faq'), ('web', 'Page'), ('web', 'SeoOverride'),
    ('web', 'CustomerLogo'), ('web', 'Testimonial'), ('web', 'Plan'), ('web', 'TeamMember'),
    ('web', 'Office'), ('web', 'Partner'),
    ('blog', 'Category'), ('blog', 'Author'), ('blog', 'Post'),
    ('careers', 'JobOpening'),
]


def rename(text):
    for old, new in REPLACE:
        text = text.replace(old, new)
    return text


def forwards(apps, schema_editor):
    for app_label, name in MODELS:
        model = apps.get_model(app_label, name)
        fields = [f.name for f in model._meta.fields if isinstance(f, (models.CharField, models.TextField))]
        if not fields:
            continue
        match = models.Q()
        for f in fields:
            match |= models.Q(**{f'{f}__icontains': 'zyenth'})
        for obj in model.objects.filter(match):
            changed = []
            for f in fields:
                value = getattr(obj, f)
                if isinstance(value, str) and 'yenth' in value.lower():
                    new = rename(value)
                    if new != value:
                        setattr(obj, f, new)
                        changed.append(f)
            if changed:
                obj.save(update_fields=changed)


class Migration(migrations.Migration):
    dependencies = [
        ('web', '0011_roinsight_defaults'),
        ('blog', '0004_language_choices_en_ar'),
        ('careers', '0002_roinsight_consent_text'),
    ]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
