# Generated migration to remove Group B columns from UtilityRunHoursUnit3Model

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('unit3_forms', '0027_msebdgpage1entryunit4'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='dg01_b',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='dg02_b',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='ac01_b',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='ac02_b',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='chiller1_b',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='chiller2_b',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='cw1_b',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='cw2_b',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='dg01_b_units',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='dg02_b_units',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='ac01_b_units',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='ac02_b_units',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='chiller1_b_units',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='chiller2_b_units',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='cw1_b_units',
        ),
        migrations.RemoveField(
            model_name='utilityrunhoursunit3model',
            name='cw2_b_units',
        ),
    ]
