from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('unit3_forms', '0013_rename_mseb_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='msebdglog',
            name='co2_from_grid_tco2_mwh',
            field=models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True),
        ),
        migrations.AddField(
            model_name='msebdgpage1entry',
            name='co2_from_grid_tco2_mwh',
            field=models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True),
        ),
        migrations.AddField(
            model_name='msebdgpage3entry',
            name='co2_from_grid_tco2_mwh',
            field=models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True),
        ),
    ]
