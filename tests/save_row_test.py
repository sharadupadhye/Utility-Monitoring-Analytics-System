import os
import django
import json
import sys

# ensure project root is on sys.path so settings can be imported
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utility_data.settings')
django.setup()

from django.test import RequestFactory
from unit3_forms.views.unit3 import mseb_unit3_views

rf = RequestFactory()

payload = {
    # no 'id' to create new
    'date': '2025-12-30',
    'financial_year': '2025-26',
    'factory_status': 'working',
    'kvah_mseb_morning': 1000,
    'kvah_recorded': 123,
    'kwh_mseb_morning': 500,
    'kwh_recorded': 50,
    'pf_calculated': '0.50',
    'co2_from_grid_tco2_mwh': '0.36',
    'no_of_mseb_power_fails_morning': 0,
    'remark': 'test from script',
    'reset': True,
}

req = rf.post('/u3_mseb_dg/p1/save-row/', data=json.dumps(payload), content_type='application/json')
resp = mseb_unit3_views.u3_mseb_p1_save_row(req)
print('Response status:', getattr(resp, 'status_code', None))
try:
    print('Response content:', resp.content.decode())
except Exception:
    print('Could not decode response content')
