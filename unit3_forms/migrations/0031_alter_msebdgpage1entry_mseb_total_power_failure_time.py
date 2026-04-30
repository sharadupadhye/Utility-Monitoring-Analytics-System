# Generated migration

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('unit3_forms', '0030_msebdgpage1entry_mseb_total_power_failure_time'),
    ]

    operations = [
        migrations.AlterField(
            model_name='msebdgpage1entry',
            name='mseb_total_power_failure_time',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
    ]
