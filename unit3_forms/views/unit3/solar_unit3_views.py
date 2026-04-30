from django.shortcuts import render, get_object_or_404
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from ...models.models_unit3 import Solar_unit3_model
from django.core.exceptions import ValidationError
from decimal import Decimal
from django.db import transaction
from django.views.decorators.csrf import ensure_csrf_cookie
from django.core.paginator import Paginator


@ensure_csrf_cookie
def u3_mseb_p3(request):
    # Load data in pages to avoid browser hang with large datasets
    all_entries = Solar_unit3_model.objects.all().order_by('-date')
    paginator = Paginator(all_entries, 100)  # 100 rows per page
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    entries = page_obj.object_list
    return render(request, 'unit-3/solar_unit3.html', {
        "entries": entries,
        "page_obj": page_obj,
        "total_count": paginator.count,
        "total_pages": paginator.num_pages,
        "current_page": int(page_number)
    })


@require_POST
def solar_unit3_save_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    try:
        if row_id:
            obj = get_object_or_404(Solar_unit3_model, pk=row_id)
        else:
            obj = Solar_unit3_model()

        if data.get('date'):
            obj.date = data.get('date')
        if 'financial_year' in data:
            obj.financial_year = data.get('financial_year') or ''
        if 'factory_status' in data:
            obj.factory_status = data.get('factory_status') or 'working'
        if 'generation_status' in data:
            obj.generation_status = data.get('generation_status') or ''

        def _coerce_decimal(field):
            v = data.get(field)
            if v is None or v == '':
                setattr(obj, field, None)
            else:
                try:
                    setattr(obj, field, Decimal(str(v)))
                except Exception:
                    setattr(obj, field, None)

        dec_fields = ['solar_electricity_generated_kwh','solar_specific_yield','expected_solar_generation_kwh','solar_generation_yield_pct','co2_emissions_prevented_tco2_mwh','remark']
        for f in dec_fields:
            if f == 'remark':
                obj.remark = data.get('remark','')
            else:
                _coerce_decimal(f)

        obj.full_clean()
        obj.save()
        return JsonResponse({'success': True, 'id': obj.id})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def solar_unit3_delete_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    if not row_id:
        return JsonResponse({'success': False, 'error': 'Missing id'}, status=400)
    try:
        obj = get_object_or_404(Solar_unit3_model, pk=row_id)
        obj.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def solar_unit3_bulk_save(request):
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
                obj = Solar_unit3_model.objects.get(pk=rid)
                was_new = False
            else:
                obj = Solar_unit3_model()
                was_new = True
            if data.get('date'):
                obj.date = data.get('date')
            obj.financial_year = data.get('financial_year','')
            obj.factory_status = data.get('factory_status','working')
            obj.generation_status = data.get('generation_status','')
            for f in ['solar_electricity_generated_kwh','solar_specific_yield','expected_solar_generation_kwh','solar_generation_yield_pct','co2_emissions_prevented_tco2_mwh']:
                v = data.get(f)
                if v is None or v == '':
                    setattr(obj, f, None)
                else:
                    try:
                        setattr(obj, f, Decimal(str(v)))
                    except Exception:
                        setattr(obj, f, None)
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
def solar_unit3_validate_rows(request):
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
            tmp = Solar_unit3_model()
            if data.get('date'):
                tmp.date = data.get('date')
            tmp.financial_year = data.get('financial_year','')
            tmp.factory_status = data.get('factory_status','working')
            tmp.generation_status = data.get('generation_status','')
            for f in ['solar_electricity_generated_kwh','solar_specific_yield','expected_solar_generation_kwh','solar_generation_yield_pct','co2_emissions_prevented_tco2_mwh']:
                v = data.get(f)
                if v is None or v == '':
                    setattr(tmp, f, None)
                else:
                    try:
                        setattr(tmp, f, Decimal(str(v)))
                    except Exception:
                        setattr(tmp, f, None)
            try:
                tmp.compute_derived()
            except Exception:
                pass
            expected = {
                'solar_generation_yield_pct': tmp.solar_generation_yield_pct,
                'solar_electricity_generated_kwh': tmp.solar_electricity_generated_kwh,
                'expected_solar_generation_kwh': tmp.expected_solar_generation_kwh,
                'solar_specific_yield': tmp.solar_specific_yield,
                'co2_emissions_prevented_tco2_mwh': tmp.co2_emissions_prevented_tco2_mwh,
            }
            suggestions.append({'index': idx, 'expected': expected})
        except Exception as e:
            suggestions.append({'index': idx, 'error': str(e)})
    return JsonResponse({'success': True, 'suggestions': suggestions})


