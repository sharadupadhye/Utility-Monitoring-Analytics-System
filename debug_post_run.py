import os, json
os.environ.setdefault('DJANGO_SETTINGS_MODULE','utility_data.settings')
import django
django.setup()
from django.test import Client
c=Client()
url = '/u3_mseb_dg/p1/save-row/'
payload = {
    'date': '2026-01-08',
    'financial_year': '2025-26',
    'factory_status': 'working',
    'kvah_mseb_morning': 20000,
    'kvah_recorded': 100,
    'kwh_mseb_morning': 20000,
    'kwh_recorded': 50,
    'pf_calculated': '0.50',
    'co2_from_grid_tco2_mwh': '0.7270',
    'remark': 'debug save',
    'reset': True
}
resp = c.post(url, data=json.dumps(payload), content_type='application/json')
print('STATUS', resp.status_code)
try:
    print(resp.json())
except Exception:
    print(resp.content)
