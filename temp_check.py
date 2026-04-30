from unit3_forms.models.models_unit3 import UtilityRunHoursUnit3Model
from datetime import date
entry = UtilityRunHoursUnit3Model.objects.filter(date=date(2026, 3, 28)).first()
if entry:
    print(f'dg01_a: {entry.dg01_a}, dg02_a: {entry.dg02_a}')
else:
    print('No entry for that date')