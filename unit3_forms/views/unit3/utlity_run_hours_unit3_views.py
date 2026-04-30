from django.shortcuts import render, get_object_or_404
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from ...models.models_unit3 import UtilityRunHoursUnit3Model, DG_unit3_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.views.decorators.csrf import ensure_csrf_cookie
from django.core.paginator import Paginator


@ensure_csrf_cookie
def utlity_run_hours_unit3(request):
    # Load data in pages to avoid browser hang with large datasets
    all_entries = UtilityRunHoursUnit3Model.objects.all().order_by('-date')
    paginator = Paginator(all_entries, 100)  # 100 rows per page
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    entries = page_obj.object_list
    
    # Fetch DG data for the dates in entries
    dates = [entry.date for entry in entries]
    dg_entries = DG_unit3_model.objects.filter(date__in=dates)
    dg_dict = {dg.date: dg for dg in dg_entries}
    # Create dg_units_dict for template
    dg_units_dict = {}
    for date, dg in dg_dict.items():
        dg_units_dict[date.strftime('%Y-%m-%d')] = {
            'dg1_diesel': str(getattr(dg, 'dg1_daily_runhour_diesel_available_ltr') or ''),
            'dg2_diesel': str(getattr(dg, 'dg2_daily_runhour_diesel_available_ltr') or ''),
            'dg1_daily': str(getattr(dg, 'dg1_total_runhours') or ''),
            'dg2_daily': str(getattr(dg, 'dg2_total_runhours') or ''),
        }
    # Add DG values to entries
    for entry in entries:
        dg = dg_dict.get(entry.date)
        entry.dg1_daily = getattr(dg, 'dg1_total_runhours', '') if dg else ''
        entry.dg2_daily = getattr(dg, 'dg2_total_runhours', '') if dg else ''
    return render(request, 'unit-3/utlity_run_hours_unit3.html', {
        "entries": entries,
        "dg_units_dict": json.dumps(dg_units_dict),
        "page_obj": page_obj,
        "total_count": paginator.count,
        "total_pages": paginator.num_pages,
        "current_page": int(page_number)
    })


@require_POST
def utility_run_hours_unit3_save_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    try:
        if row_id:
            obj = get_object_or_404(UtilityRunHoursUnit3Model, pk=row_id)
        else:
            obj = UtilityRunHoursUnit3Model()

        if data.get('date'):
            obj.date = data.get('date')
        if 'financial_year' in data:
            obj.financial_year = data.get('financial_year') or ''
        if 'factory_status' in data:
            obj.factory_status = data.get('factory_status') or 'working'

        # integer coercion for fields
        def _coerce_int(field):
            v = data.get(field)
            if v is None or v == '':
                setattr(obj, field, None)
            else:
                try:
                    setattr(obj, field, int(v))
                except Exception:
                    setattr(obj, field, None)

        # Accept cumulative reading fields and units
        cumulative_fields = ['dg01_a','dg02_a','ac01_a','ac02_a','chiller1_a','chiller2_a','cw1_a','cw2_a',
                      'dg01_b','dg02_b','ac01_b','ac02_b','chiller1_b','chiller2_b','cw1_b','cw2_b',
                      'dg01_a_units','dg02_a_units','ac01_a_units','ac02_a_units','chiller1_a_units','chiller2_a_units','cw1_a_units','cw2_a_units',
                      'dg01_b_units','dg02_b_units','ac01_b_units','ac02_b_units','chiller1_b_units','chiller2_b_units','cw1_b_units','cw2_b_units']
        for f in cumulative_fields:
            _coerce_int(f)

        obj.remark = data.get('remark','')

        obj.full_clean()
        obj.save()
        return JsonResponse({'success': True, 'id': obj.id})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def utility_run_hours_unit3_delete_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    if not row_id:
        return JsonResponse({'success': False, 'error': 'Missing id'}, status=400)
    try:
        obj = get_object_or_404(UtilityRunHoursUnit3Model, pk=row_id)
        obj.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def utility_run_hours_unit3_bulk_save(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    rows = payload.get('rows')
    if not isinstance(rows, list):
        return JsonResponse({'success': False, 'error': 'Missing rows list'}, status=400)
    errors = []
    created_map = []
    objs = []
    for idx, data in enumerate(rows):
        try:
            rid = data.get('id')
            if rid:
                obj = UtilityRunHoursUnit3Model.objects.get(pk=rid)
                was_new = False
            else:
                obj = UtilityRunHoursUnit3Model()
                was_new = True
            if data.get('date'):
                obj.date = data.get('date')
            obj.financial_year = data.get('financial_year','')
            obj.factory_status = data.get('factory_status','working')
            # coerce ints for fields
            cumulative_fields = ['dg01_a','dg02_a','ac01_a','ac02_a','chiller1_a','chiller2_a','cw1_a','cw2_a',
                      'dg01_b','dg02_b','ac01_b','ac02_b','chiller1_b','chiller2_b','cw1_b','cw2_b',
                      'dg01_a_units','dg02_a_units','ac01_a_units','ac02_a_units','chiller1_a_units','chiller2_a_units','cw1_a_units','cw2_a_units',
                      'dg01_b_units','dg02_b_units','ac01_b_units','ac02_b_units','chiller1_b_units','chiller2_b_units','cw1_b_units','cw2_b_units']
            for f in cumulative_fields:
                v = data.get(f)
                if v is None or v == '':
                    setattr(obj, f, None)
                else:
                    try:
                        setattr(obj, f, int(v))
                    except Exception:
                        setattr(obj, f, None)
            # Note: Units fields (dg01_a_units, etc.) are NOT taken from client
            # They will be computed server-side in the save() method
            obj.remark = data.get('remark','')
            objs.append((idx, obj, was_new))
        except Exception as e:
            errors.append({'index': idx, 'error': str(e)})
    if errors:
        return JsonResponse({'success': False, 'error': errors}, status=400)
    try:
        with transaction.atomic():
            for idx, obj, was_new in objs:
                obj.full_clean()
                obj.save()
                if was_new:
                    created_map.append({'temp_index': idx, 'id': obj.id})
    except ValidationError as ve:
        return JsonResponse({'success': False, 'error': ve.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
    return JsonResponse({'success': True, 'created_map': created_map})


@require_POST
def utility_run_hours_unit3_validate_rows(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    rows = payload.get('rows')
    if not isinstance(rows, list):
        return JsonResponse({'success': False, 'error': 'Missing rows list'}, status=400)
    suggestions = []
    for idx, data in enumerate(rows):
        try:
            tmp = UtilityRunHoursUnit3Model()
            if data.get('date'):
                tmp.date = data.get('date')
            tmp.financial_year = data.get('financial_year','')
            tmp.factory_status = data.get('factory_status','working')
            for f in ['dg01_a','dg02_a','ac01_a','ac02_a','chiller1_a','chiller2_a','cw1_a','cw2_a','dg01_b','dg02_b','ac01_b','ac02_b','chiller1_b','chiller2_b','cw1_b','cw2_b']:
                v = data.get(f)
                if v is None or v == '':
                    setattr(tmp, f, None)
                else:
                    try:
                        setattr(tmp, f, int(v))
                    except Exception:
                        setattr(tmp, f, None)
            try:
                tmp.compute_derived()
            except Exception:
                pass
            expected = {
                # DG units come from DG model, not calculated
                # 'dg01_a_units': tmp.dg01_a_units,
                # 'dg02_a_units': tmp.dg02_a_units,
                'ac01_a_units': tmp.ac01_a_units,
                'ac02_a_units': tmp.ac02_a_units,
                'chiller1_a_units': tmp.chiller1_a_units,
                'chiller2_a_units': tmp.chiller2_a_units,
                'cw1_a_units': tmp.cw1_a_units,
                'cw2_a_units': tmp.cw2_a_units,
                'dg01_b_units': tmp.dg01_b_units,
                'dg02_b_units': tmp.dg02_b_units,
                'ac01_b_units': tmp.ac01_b_units,
                'ac02_b_units': tmp.ac02_b_units,
                'chiller1_b_units': tmp.chiller1_b_units,
                'chiller2_b_units': tmp.chiller2_b_units,
                'cw1_b_units': tmp.cw1_b_units,
                'cw2_b_units': tmp.cw2_b_units,
            }
            suggestions.append({'index': idx, 'expected': expected})
        except Exception as e:
            suggestions.append({'index': idx, 'error': str(e)})
    return JsonResponse({'success': True, 'suggestions': suggestions})


@require_POST
def utlity_run_hours_unit3_get_dg_data(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
        date_str = data.get('date')
        if not date_str:
            return JsonResponse({'success': False, 'error': 'Date required'}, status=400)
        from datetime import datetime
        date_obj = datetime.fromisoformat(date_str).date()
        dg_entry = DG_unit3_model.objects.filter(date=date_obj).first()
        if dg_entry:
            return JsonResponse({
                'success': True,
                'dg1_total_runhours': float(dg_entry.dg1_total_runhours) if dg_entry.dg1_total_runhours else None,
                'dg2_total_runhours': float(dg_entry.dg2_total_runhours) if dg_entry.dg2_total_runhours else None,
                'dg1_daily_runhour_diesel_available_ltr': dg_entry.dg1_daily_runhour_diesel_available_ltr,
                'dg2_daily_runhour_diesel_available_ltr': dg_entry.dg2_daily_runhour_diesel_available_ltr
            })
        else:
            return JsonResponse({'success': True, 'dg1_total_runhours': None, 'dg2_total_runhours': None, 'dg1_daily_runhour_diesel_available_ltr': None, 'dg2_daily_runhour_diesel_available_ltr': None})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)