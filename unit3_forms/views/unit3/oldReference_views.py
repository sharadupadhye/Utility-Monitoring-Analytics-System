
from ...models.models_unit3 import MSEBDGLog, MSEBDGEntry
import json
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from django.core.exceptions import ValidationError

def old_reference(request):
    entries = MSEBDGEntry.objects.all().order_by('-date')  # latest first
    return render(request, 'unit-3/old_reference.html', {"entries": entries})


def _safe_val(v):
    if v is None or v == '' or v == 'null':
        return None
    return v

NUMERIC_FIELDS = [
    'kvah_mseb_morning','kvah_recorded','kwh_mseb_morning','kwh_recorded',
    'pf_calculated','no_of_mseb_power_fails_morning','dg01_hr','dg02_hr',
    'dg1_reading','dg1_units','dg2_reading','dg2_units','dg_gen_electricity',
    'dg1_diesel_used','dg2_diesel_used','dg01_refilled','dg02_refilled','emergency_tank','total_refilled','fire_hydrant_pump','diesel_refilled'
]

@require_POST
def u3_mseb_dg_save_row(request):
    """
    AJAX endpoint to save a single row (create or update)
    Expects JSON body with fields; if id present -> update else create.
    Returns JSON { success: True, id: <id> }
    """
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception as e:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    row_id = data.get('id')
    try:
        if row_id:
            obj = get_object_or_404(MSEBDGLog, pk=row_id)
        else:
            obj = MSEBDGLog()

        # required fields and strings
        if data.get('date'):
            obj.date = data.get('date')
        if 'financial_year' in data:
            obj.financial_year = data.get('financial_year') or ''
        if 'factory_status' in data:
            obj.factory_status = data.get('factory_status') or 'working'
        # numeric fields
        for f in NUMERIC_FIELDS:
            v = data.get(f)
            if v is None or v == '':
                setattr(obj, f, None)
            else:
                setattr(obj, f, v)
        # remark
        obj.remark = data.get('remark', '')

        # save
        obj.full_clean()
        obj.save()
        return JsonResponse({'success': True, 'id': obj.id})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def u3_mseb_dg_delete_row(request):
    """
    AJAX endpoint to delete a single row. Expects JSON { id: <id> }
    """
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    row_id = data.get('id')
    if not row_id:
        return JsonResponse({'success': False, 'error': 'Missing id'}, status=400)
    try:
        obj = get_object_or_404(MSEBDGLog, pk=row_id)
        obj.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def u3_mseb_dg_bulk_save(request):
    """
    Bulk save endpoint. Accepts JSON { rows: [ {...}, {...} ] }
    Returns created_map: list of { temp_index, id } so front-end can set new ids.
    """
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    rows = payload.get('rows')
    if not isinstance(rows, list):
        return JsonResponse({'success': False, 'error': 'Missing rows list'}, status=400)

    created_map = []
    errors = []

    for idx, data in enumerate(rows):
        try:
            row_id = data.get('id')
            if row_id:
                obj = MSEBDGLog.objects.get(pk=row_id)
            else:
                obj = MSEBDGLog()

            if data.get('date'):
                obj.date = data.get('date')
            if 'financial_year' in data:
                obj.financial_year = data.get('financial_year') or ''
            if 'factory_status' in data:
                obj.factory_status = data.get('factory_status') or 'working'

            for f in NUMERIC_FIELDS:
                v = data.get(f)
                if v is None or v == '':
                    setattr(obj, f, None)
                else:
                    setattr(obj, f, v)

            obj.remark = data.get('remark', '')

            obj.full_clean()
            obj.save()

            # if it was created now (no id passed), report mapping
            if not row_id:
                created_map.append({'temp_index': idx, 'id': obj.id})
        except ValidationError as e:
            errors.append({'index': idx, 'error': e.message_dict})
        except Exception as e:
            errors.append({'index': idx, 'error': str(e)})

    if errors:
        return JsonResponse({'success': False, 'error': errors}, status=400)

    return JsonResponse({'success': True, 'created_map': created_map})
