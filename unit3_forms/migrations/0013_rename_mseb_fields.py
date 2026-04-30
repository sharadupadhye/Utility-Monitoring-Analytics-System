from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('unit3_forms', '0012_rename_dg1_reading_msebdgpage1entry_kwh_after_production_and_more'),
    ]

    operations = [
        # Rename fields on MSEBDGLog
        migrations.RenameField(
            model_name='msebdglog',
            old_name='kvah_after_production',
            new_name='kvah_mseb_morning',
        ),
        migrations.RenameField(
            model_name='msebdglog',
            old_name='kvah_total_24hr',
            new_name='kvah_recorded',
        ),
        migrations.RenameField(
            model_name='msebdglog',
            old_name='kwh_after_production',
            new_name='kwh_mseb_morning',
        ),
        migrations.RenameField(
            model_name='msebdglog',
            old_name='kwh_total_24hr',
            new_name='kwh_recorded',
        ),
        migrations.RenameField(
            model_name='msebdglog',
            old_name='msef_failure_hrs',
            new_name='pf_calculated',
        ),
        migrations.RenameField(
            model_name='msebdglog',
            old_name='no_of_interruptions',
            new_name='no_of_mseb_power_fails_morning',
        ),

        # Rename fields on MSEBDGPage1Entry
        migrations.RenameField(
            model_name='msebdgpage1entry',
            old_name='kvah_after_production',
            new_name='kvah_mseb_morning',
        ),
        migrations.RenameField(
            model_name='msebdgpage1entry',
            old_name='kvah_total_24hr',
            new_name='kvah_recorded',
        ),
        migrations.RenameField(
            model_name='msebdgpage1entry',
            old_name='kwh_after_production',
            new_name='kwh_mseb_morning',
        ),
        migrations.RenameField(
            model_name='msebdgpage1entry',
            old_name='kwh_total_24hr',
            new_name='kwh_recorded',
        ),
        migrations.RenameField(
            model_name='msebdgpage1entry',
            old_name='msef_failure_hrs',
            new_name='pf_calculated',
        ),
        migrations.RenameField(
            model_name='msebdgpage1entry',
            old_name='no_of_interruptions',
            new_name='no_of_mseb_power_fails_morning',
        ),

        # Rename fields on MSEBDGPage3Entry
        migrations.RenameField(
            model_name='msebdgpage3entry',
            old_name='msef_failure_hrs',
            new_name='pf_calculated',
        ),
        migrations.RenameField(
            model_name='msebdgpage3entry',
            old_name='no_of_interruptions',
            new_name='no_of_mseb_power_fails_morning',
        ),
        migrations.RenameField(
            model_name='msebdgpage3entry',
            old_name='kwh_after_production',
            new_name='kwh_mseb_morning',
        ),
        migrations.RenameField(
            model_name='msebdgpage3entry',
            old_name='kwh_total_24hr',
            new_name='kwh_recorded',
        ),
    ]
