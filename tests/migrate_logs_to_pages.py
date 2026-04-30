from django.db import transaction
from unit3_forms.models.models_unit3 import MSEBDGLog, MSEBDGPage1Entry, MSEBDGPage2Entry, MSEBDGPage3Entry

with transaction.atomic():
    total = 0
    created = {'p1':0,'p2':0,'p3':0}
    updated = {'p1':0,'p2':0,'p3':0}
    for lg in MSEBDGLog.objects.all():
        total += 1
        p1_defaults = {
            'financial_year': lg.financial_year,
            'factory_status': lg.factory_status,
            'kvah_mseb_morning': lg.kvah_mseb_morning,
            'kvah_recorded': lg.kvah_recorded,
            'dg1_reading': lg.dg1_reading,
            'dg1_units': lg.dg1_units,
            'dg2_reading': lg.dg2_reading,
            'dg2_units': lg.dg2_units,
            'dg_gen_electricity': lg.dg_gen_electricity,
            'remark': getattr(lg, 'remark', None) or getattr(lg, 'remark', None) or ''
        }
        p1_obj, p1_created = MSEBDGPage1Entry.objects.update_or_create(date=lg.date, defaults=p1_defaults)
        created['p1' if p1_created else 'p1'] += 1 if p1_created else 0
        updated['p1' if not p1_created else 'p1'] += 0 if p1_created else 1

        p2_defaults = {
            'financial_year': lg.financial_year,
            'factory_status': lg.factory_status,
            'dg1_reading': lg.dg1_reading,
            'dg1_units': lg.dg1_units,
            'dg2_reading': lg.dg2_reading,
            'dg2_units': lg.dg2_units,
            'dg_gen_electricity': lg.dg_gen_electricity,
            'dg1_diesel_used': lg.dg1_diesel_used,
            'dg2_diesel_used': lg.dg2_diesel_used,
            'dg01_refilled': lg.dg01_refilled,
            'dg02_refilled': lg.dg02_refilled,
            'emergency_tank': lg.emergency_tank,
            'total_refilled': lg.total_refilled,
            'fire_hydrant_pump': lg.fire_hydrant_pump,
            'diesel_refilled': lg.diesel_refilled,
            'remark': getattr(lg, 'remark', '')
        }
        p2_obj, p2_created = MSEBDGPage2Entry.objects.update_or_create(date=lg.date, defaults=p2_defaults)
        created['p2' if p2_created else 'p2'] += 1 if p2_created else 0
        updated['p2' if not p2_created else 'p2'] += 0 if p2_created else 1

        p3_defaults = {
            'financial_year': lg.financial_year,
            'factory_status': lg.factory_status,
            'pf_calculated': lg.pf_calculated,
            'no_of_mseb_power_fails_morning': lg.no_of_mseb_power_fails_morning,
            'dg01_hr': getattr(lg, 'dg01_hr', None),
            'dg02_hr': getattr(lg, 'dg02_hr', None),
            'kwh_mseb_morning': lg.kwh_mseb_morning,
            'kwh_recorded': lg.kwh_recorded,
            'remark': getattr(lg, 'remark', '')
        }
        p3_obj, p3_created = MSEBDGPage3Entry.objects.update_or_create(date=lg.date, defaults=p3_defaults)
        created['p3' if p3_created else 'p3'] += 1 if p3_created else 0
        updated['p3' if not p3_created else 'p3'] += 0 if p3_created else 1

    # print summary
    print('Processed', total, 'rows from MSEBDGLog')
    print('Created:', created)
    print('Updated:', updated)
