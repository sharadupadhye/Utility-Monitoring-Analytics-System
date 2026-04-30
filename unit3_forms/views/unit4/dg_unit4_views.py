import json

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.exceptions import ValidationError
from decimal import Decimal
from django.db import transaction
from django.core.paginator import Paginator

from ...models.models_unit4 import DG_unit4_model


def u4_dg_p2(request):
    all_entries = DG_unit4_model.objects.all().order_by('-date')
    paginator = Paginator(all_entries, 100)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    context = {
        'entries': page_obj.object_list,
        'page_obj': page_obj,
        'current_page': page_obj.number,
        'total_pages': paginator.num_pages,
        'total_count': paginator.count,
    }
    return render(request, 'unit-4/dg_unit4.html', context)


@require_POST
def dg_unit4_save_row(request):
    raw_body = request.body.decode('utf-8')
    try:
        data = json.loads(raw_body)
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    try:
        if row_id:
            obj = get_object_or_404(DG_unit4_model, pk=row_id)
        else:
            obj = DG_unit4_model()

        if data.get('date'):
            obj.date = data.get('date')
        if 'financial_year' in data:
            obj.financial_year = data.get('financial_year') or ''
        if 'factory_status' in data:
            obj.factory_status = data.get('factory_status') or 'working'

        def _coerce_decimal(field):
            v = data.get(field)
            if v is None or v == '':
                setattr(obj, field, None)
            else:
                try:
                    setattr(obj, field, Decimal(str(v)))
                except Exception:
                    setattr(obj, field, None)

        dec_fields = [
            'dg1_total_runhours','dg2_total_runhours','dg1_diesel_till_date','dg2_diesel_till_date',
            'dg1_diesel_level_pct','dg2_diesel_level_pct','dg1_diesel_refilled_ltr','dg2_diesel_refilled_ltr',
            'dg1_daily_runhour_diesel_available_ltr','dg2_daily_runhour_diesel_available_ltr',
            'dg1_approx_diesel_consumed_ltr','dg2_approx_diesel_consumed_ltr','dg1_kwh','dg2_kwh',
            'total_energy_generated_by_dgs','dg1_diesel_consumed_lit','dg2_diesel_consumed_lit',
            'dg1_fuel_efficiency_kwh_per_lit','dg2_fuel_efficiency_kwh_per_lit','overall_dg_fuel_efficiency',
            'co2_dg1_tco2','co2_dg2_tco2','total_co2_from_dgs','remark'
        ]
        for f in dec_fields:
            if f == 'remark':
                obj.remark = data.get('remark', '')
            else:
                _coerce_decimal(f)

        obj.full_clean()
        obj.save()
        try:
            prev = DG_unit4_model.objects.filter(date__lt=obj.date).order_by('-date').first()
            if prev:
                prev.compute_derived()
                prev.full_clean()
                prev.save()
        except Exception:
            pass
        try:
            nxt = DG_unit4_model.objects.filter(date__gt=obj.date).order_by('date').first()
            if nxt:
                nxt.compute_derived()
                nxt.full_clean()
                nxt.save()
        except Exception:
            pass
        return JsonResponse({'success': True, 'id': obj.id})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def dg_unit4_delete_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    if not row_id:
        return JsonResponse({'success': False, 'error': 'Missing id'}, status=400)
    try:
        obj = get_object_or_404(DG_unit4_model, pk=row_id)
        obj.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def dg_unit4_bulk_save(request):
    raw_body = request.body.decode('utf-8')
    try:
        payload = json.loads(raw_body)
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
                obj = DG_unit4_model.objects.get(pk=rid)
                was_new = False
            else:
                obj = DG_unit4_model()
                was_new = True
            if data.get('date'):
                obj.date = data.get('date')
            obj.financial_year = data.get('financial_year', '')
            obj.factory_status = data.get('factory_status', 'working')
            for f in [
                'dg1_total_runhours','dg2_total_runhours','dg1_diesel_till_date','dg2_diesel_till_date',
                'dg1_diesel_level_pct','dg2_diesel_level_pct','dg1_diesel_refilled_ltr','dg2_diesel_refilled_ltr',
                'dg1_daily_runhour_diesel_available_ltr','dg2_daily_runhour_diesel_available_ltr',
                'dg1_approx_diesel_consumed_ltr','dg2_approx_diesel_consumed_ltr','dg1_kwh','dg2_kwh',
                'total_energy_generated_by_dgs','dg1_diesel_consumed_lit','dg2_diesel_consumed_lit',
                'dg1_fuel_efficiency_kwh_per_lit','dg2_fuel_efficiency_kwh_per_lit',
                'overall_dg_fuel_efficiency','co2_dg1_tco2','co2_dg2_tco2','total_co2_from_dgs'
            ]:
                v = data.get(f)
                if v is None or v == '':
                    setattr(obj, f, None)
                else:
                    try:
                        setattr(obj, f, Decimal(str(v)))
                    except Exception:
                        setattr(obj, f, None)
            obj.remark = data.get('remark', '')
            objs.append((idx, obj, was_new))
        except Exception as e:
            errors.append({'index': idx, 'error': str(e)})
    if errors:
        return JsonResponse({'success': False, 'error': errors}, status=400)
    try:
        with transaction.atomic():
            saved_dates = []
            for idx, obj, was_new in objs:
                obj.full_clean()
                obj.save()
                if was_new:
                    created_map.append({'temp_index': idx, 'id': obj.id})
                if obj.date is not None:
                    saved_dates.append(obj.date)
            recompute_ids = set()
            for date in saved_dates:
                prev = DG_unit4_model.objects.filter(date__lt=date).order_by('-date').first()
                if prev:
                    recompute_ids.add(prev.id)
                nxt = DG_unit4_model.objects.filter(date__gt=date).order_by('date').first()
                if nxt:
                    recompute_ids.add(nxt.id)
            for rid in recompute_ids:
                try:
                    row = DG_unit4_model.objects.get(pk=rid)
                    row.compute_derived()
                    row.full_clean()
                    row.save()
                except Exception:
                    pass
    except ValidationError as ve:
        return JsonResponse({'success': False, 'error': ve.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
    return JsonResponse({'success': True, 'created_map': created_map})


@require_POST
def dg_unit4_validate_rows(request):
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
            tmp = DG_unit4_model()
            if data.get('date'):
                tmp.date = data.get('date')
            tmp.financial_year = data.get('financial_year', '')
            tmp.factory_status = data.get('factory_status', 'working')
            for f in [
                'dg1_total_runhours','dg2_total_runhours','dg1_diesel_till_date','dg2_diesel_till_date',
                'dg1_diesel_level_pct','dg2_diesel_level_pct','dg1_diesel_refilled_ltr','dg2_diesel_refilled_ltr',
                'dg1_daily_runhour_diesel_available_ltr','dg2_daily_runhour_diesel_available_ltr',
                'dg1_approx_diesel_consumed_ltr','dg2_approx_diesel_consumed_ltr','dg1_kwh','dg2_kwh',
                'total_energy_generated_by_dgs','dg1_diesel_consumed_lit','dg2_diesel_consumed_lit',
                'dg1_fuel_efficiency_kwh_per_lit','dg2_fuel_efficiency_kwh_per_lit',
                'overall_dg_fuel_efficiency','co2_dg1_tco2','co2_dg2_tco2','total_co2_from_dgs'
            ]:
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
                'dg1_daily_runhour_diesel_available_ltr': getattr(tmp, 'dg1_daily_runhour_diesel_available_ltr', None),
                'dg2_daily_runhour_diesel_available_ltr': getattr(tmp, 'dg2_daily_runhour_diesel_available_ltr', None),
                'dg1_approx_diesel_consumed_ltr': tmp.dg1_approx_diesel_consumed_ltr,
                'dg2_approx_diesel_consumed_ltr': tmp.dg2_approx_diesel_consumed_ltr,
                'dg1_kwh': tmp.dg1_kwh,
                'dg2_kwh': tmp.dg2_kwh,
                'total_energy_generated_by_dgs': tmp.total_energy_generated_by_dgs,
                'dg1_diesel_consumed_lit': tmp.dg1_diesel_consumed_lit,
                'dg2_diesel_consumed_lit': tmp.dg2_diesel_consumed_lit,
                'dg1_fuel_efficiency_kwh_per_lit': tmp.dg1_fuel_efficiency_kwh_per_lit,
                'dg2_fuel_efficiency_kwh_per_lit': tmp.dg2_fuel_efficiency_kwh_per_lit,
                'overall_dg_fuel_efficiency': tmp.overall_dg_fuel_efficiency,
                'co2_dg1_tco2': tmp.co2_dg1_tco2,
                'co2_dg2_tco2': tmp.co2_dg2_tco2,
                'total_co2_from_dgs': tmp.total_co2_from_dgs,
            }
            suggestions.append({'index': idx, 'expected': expected})
        except Exception as e:
            suggestions.append({'index': idx, 'error': str(e)})
    return JsonResponse({'success': True, 'suggestions': suggestions})
