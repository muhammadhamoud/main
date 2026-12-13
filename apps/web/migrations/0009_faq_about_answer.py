from django.db import migrations

OLD = 'We are a hospitality data company. We do not compete with the big BI tools; we give you a ready commercial setup.'
NEW = ('We are a hospitality data company. We measure ourselves by your morning, not against other BI tools: '
       'your numbers arrive on time, in one place, ready for the next decision.')


def forward(apps, schema_editor):
    # Only the seeded text changes; an answer edited in the admin is left alone.
    apps.get_model('web', 'Faq').objects.filter(page='about', answer=OLD).update(answer=NEW)


def backward(apps, schema_editor):
    apps.get_model('web', 'Faq').objects.filter(page='about', answer=NEW).update(answer=OLD)


class Migration(migrations.Migration):
    dependencies = [('web', '0008_faq_insights_page')]
    operations = [migrations.RunPython(forward, backward)]
