"""The blog covers any PMS, not only OPERA: rename the 'opera' category to 'pms' and keep its posts."""
from django.db import migrations


def forward(apps, schema_editor):
    Category = apps.get_model('blog', 'Category')
    old = Category.objects.filter(slug='opera').first()
    if old is None:
        return
    target = Category.objects.filter(slug='pms').first()
    if target is None:
        old.slug, old.name, old.name_ar, old.name_fr = 'pms', 'PMS', 'أنظمة إدارة الفنادق', 'PMS'
        old.save()
    else:
        apps.get_model('blog', 'Post').objects.filter(category=old).update(category=target)
        old.delete()


def backward(apps, schema_editor):
    Category = apps.get_model('blog', 'Category')
    Category.objects.filter(slug='pms').update(slug='opera', name='Opera PMS', name_ar='نظام Opera', name_fr='Opera PMS')


class Migration(migrations.Migration):
    dependencies = [('blog', '0001_initial')]
    operations = [migrations.RunPython(forward, backward)]
