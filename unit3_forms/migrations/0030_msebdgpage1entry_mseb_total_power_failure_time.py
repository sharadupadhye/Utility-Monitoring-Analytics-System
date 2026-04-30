# Generated migration

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('unit3_forms', '0029_remove_utilityrunhoursunit3model_total_units'),
    ]

    operations = [
        migrations.AddField(
            model_name='msebdgpage1entry',
            name='mseb_total_power_failure_time',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
    ]
