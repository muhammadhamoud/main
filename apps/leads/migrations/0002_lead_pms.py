from django.db import migrations, models


class Migration(migrations.Migration):
    """Any PMS, not only Opera: the yes/no "uses Opera" answer becomes the name of the PMS (old answers are kept)."""

    dependencies = [('leads', '0001_initial')]

    operations = [
        migrations.RenameField('lead', 'uses_opera', 'pms'),
        migrations.AlterField('lead', 'pms', models.CharField(
            'PMS', max_length=80, blank=True, help_text='The property management system they use.')),
    ]
