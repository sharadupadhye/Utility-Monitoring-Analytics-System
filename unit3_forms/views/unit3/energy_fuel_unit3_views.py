from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from ...models.models_unit3 import EnergyFuel_unit3_model, MSEBDGPage1Entry, DG_unit3_model, MSEBBillUnit3Model, Solar_unit3_model
from django.core.exceptions import ValidationError
from decimal import Decimal
import json
from django.db import transaction
from datetime import datetime
from django.views.decorators.csrf import ensure_csrf_cookie
from django.core.paginator import Paginator


@ensure_csrf_cookie
def energy_fuel_unit3(request):
    # Load data in pages to avoid browser hang with large datasets
    all_entries = EnergyFuel_unit3_model.objects.all().order_by('-date')
    paginator = Paginator(all_entries, 100)  # 100 rows per page
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    entries = page_obj.object_list
    return render(request, 'unit-3/energy_fuel_unit3.html', {
        'entries': entries,
        'page_obj': page_obj,
        'total_count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': int(page_number)
    })


@require_POST
def energy_fuel_unit3_save_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    try:
        if row_id:
            obj = get_object_or_404(EnergyFuel_unit3_model, pk=row_id)
        else:
            obj = EnergyFuel_unit3_model()
        if data.get('date'):
            obj.date = data.get('date')
        # Set grid_electricity_kwh from MSEB KWH recorded for the same date
        if obj.date:
            mseb_entry = MSEBDGPage1Entry.objects.filter(date=obj.date).first()
            if mseb_entry and mseb_entry.kwh_recorded is not None:
                obj.grid_electricity_kwh = Decimal(str(mseb_entry.kwh_recorded))
            # Set dg_generated_kwh from DG total energy generated for the same date
            dg_entry = DG_unit3_model.objects.filter(date=obj.date).first()
            if dg_entry:
                if dg_entry.total_energy_generated_by_dgs is not None:
                    obj.dg_generated_kwh = Decimal(str(dg_entry.total_energy_generated_by_dgs))
                if dg_entry.overall_dg_fuel_efficiency is not None:
                    obj.dg_fuel_efficiency_kwh_per_ltr = Decimal(str(dg_entry.overall_dg_fuel_efficiency))
            # Set solar_generated_kwh from Solar total electricity generated for the same date
            solar_entry = Solar_unit3_model.objects.filter(date=obj.date).first()
            if solar_entry and solar_entry.solar_electricity_generated_kwh is not None:
                obj.solar_generated_kwh = Decimal(str(solar_entry.solar_electricity_generated_kwh))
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

        dec_fields = ['grid_electricity_kwh','dg_generated_kwh','solar_generated_kwh','diesel_cost_per_ltr','grid_per_kwh_cost_cumulative','dg_fuel_efficiency_kwh_per_ltr']
        for f in dec_fields:
            _coerce_decimal(f)
        obj.remark = data.get('remark','')
        obj.full_clean()
        obj.save()
        return JsonResponse({'success': True, 'id': obj.id})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def energy_fuel_unit3_get_mseb_data(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
        date_str = data.get('date')
        if not date_str:
            return JsonResponse({'success': False, 'error': 'Missing date'}, status=400)
        try:
            date = datetime.fromisoformat(date_str).date()
        except Exception:
            return JsonResponse({'success': False, 'error': 'Invalid date'}, status=400)
        mseb_entry = MSEBDGPage1Entry.objects.filter(date=date).first()
        mseb_bill_entry = MSEBBillUnit3Model.objects.filter(date=date).first()
        return JsonResponse({
            'success': True,
            'kwh_recorded': mseb_entry.kwh_recorded if mseb_entry else None,
            'per_unit_mseb_cost_direct': mseb_bill_entry.per_unit_mseb_cost_direct if mseb_bill_entry else None,
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def energy_fuel_unit3_get_dg_data(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
        date_str = data.get('date')
        if not date_str:
            return JsonResponse({'success': False, 'error': 'Missing date'}, status=400)
        try:
            date = datetime.fromisoformat(date_str).date()
        except Exception:
            return JsonResponse({'success': False, 'error': 'Invalid date'}, status=400)
        dg_entry = DG_unit3_model.objects.filter(date=date).first()
        if dg_entry:
            return JsonResponse({
                'success': True,
                'total_energy_generated_by_dgs': dg_entry.total_energy_generated_by_dgs,
                'overall_dg_fuel_efficiency': dg_entry.overall_dg_fuel_efficiency,
            })
        else:
            return JsonResponse({
                'success': True,
                'total_energy_generated_by_dgs': None,
                'overall_dg_fuel_efficiency': None,
            })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def energy_fuel_unit3_get_solar_data(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
        date_str = data.get('date')
        if not date_str:
            return JsonResponse({'success': False, 'error': 'Missing date'}, status=400)
        try:
            date = datetime.fromisoformat(date_str).date()
        except Exception:
            return JsonResponse({'success': False, 'error': 'Invalid date'}, status=400)
        solar_entry = Solar_unit3_model.objects.filter(date=date).first()
        if solar_entry:
            return JsonResponse({
                'success': True,
                'solar_electricity_generated_kwh': solar_entry.solar_electricity_generated_kwh,
            })
        else:
            return JsonResponse({
                'success': True,
                'solar_electricity_generated_kwh': None,
            })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def energy_fuel_unit3_delete_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    if not row_id:
        return JsonResponse({'success': False, 'error': 'Missing id'}, status=400)
    try:
        obj = get_object_or_404(EnergyFuel_unit3_model, pk=row_id)
        obj.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def energy_fuel_unit3_bulk_save(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    
    print('\n' + '='*60)
    print('ENERGY FUEL BULK SAVE - DATA RECEIVED FROM FRONTEND')
    print('='*60)
    print(f'Total rows to save: {len(payload.get("rows", []))}')
    import pprint
    pprint.pprint(payload)
    print('='*60 + '\n')
    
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
                obj = EnergyFuel_unit3_model.objects.get(pk=rid)
                was_new = False
            else:
                obj = EnergyFuel_unit3_model()
                was_new = True
            if data.get('date'):
                obj.date = data.get('date')
            obj.financial_year = data.get('financial_year','')
            obj.factory_status = data.get('factory_status','working')
            
            # All decimal fields to be saved
            dec_fields = [
                'grid_electricity_kwh',
                'dg_generated_kwh',
                'total_grid_plus_dg_kwh',  # Note: frontend sends total_grid_dg_kwh, backend field is total_grid_plus_dg_kwh
                'solar_generated_kwh',
                'total_grid_dg_solar_kwh',
                'diesel_cost_per_ltr',
                'grid_per_kwh_cost_cumulative',
                'total_cost_grid_mseb',
                'dg_fuel_efficiency_kwh_per_ltr',
                'cost_per_kwh_dg',
                'cost_per_kwh_solar',
                'cost_savings_from_solar'
            ]
            for f in dec_fields:
                # Map frontend field name to backend field name
                frontend_field = 'total_grid_dg_kwh' if f == 'total_grid_plus_dg_kwh' else f
                v = data.get(frontend_field)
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
        print('\n' + '='*60)
        print('ENERGY FUEL DATA BEING SAVED TO DATABASE')
        print('='*60)
        with transaction.atomic():
            for idx, obj, was_new in objs:
                print(f'\nRow {idx} ({"NEW" if was_new else "UPDATE"}):')
                print(f'  date: {obj.date}')
                print(f'  financial_year: {obj.financial_year}')
                print(f'  factory_status: {obj.factory_status}')
                print(f'  grid_electricity_kwh: {obj.grid_electricity_kwh}')
                print(f'  dg_generated_kwh: {obj.dg_generated_kwh}')
                print(f'  total_grid_plus_dg_kwh: {obj.total_grid_plus_dg_kwh}')
                print(f'  solar_generated_kwh: {obj.solar_generated_kwh}')
                print(f'  total_grid_dg_solar_kwh: {obj.total_grid_dg_solar_kwh}')
                print(f'  diesel_cost_per_ltr: {obj.diesel_cost_per_ltr}')
                print(f'  grid_per_kwh_cost_cumulative: {obj.grid_per_kwh_cost_cumulative}')
                print(f'  total_cost_grid_mseb: {obj.total_cost_grid_mseb}')
                print(f'  dg_fuel_efficiency_kwh_per_ltr: {obj.dg_fuel_efficiency_kwh_per_ltr}')
                print(f'  cost_per_kwh_dg: {obj.cost_per_kwh_dg}')
                print(f'  cost_per_kwh_solar: {obj.cost_per_kwh_solar}')
                print(f'  cost_savings_from_solar: {obj.cost_savings_from_solar}')
                print(f'  remark: {obj.remark}')
                obj.full_clean()
                obj.save()
                if was_new:
                    created_map.append({'temp_index': idx, 'id': obj.id})
                    print(f'  Saved as ID: {obj.id}')
        print('='*60 + '\n')
    except ValidationError as ve:
        return JsonResponse({'success': False, 'error': ve.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
    return JsonResponse({'success': True, 'created_map': created_map})


@require_POST
def energy_fuel_unit3_validate_rows(request):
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
            tmp = EnergyFuel_unit3_model()
            if data.get('date'):
                tmp.date = data.get('date')
            tmp.financial_year = data.get('financial_year','')
            tmp.factory_status = data.get('factory_status','working')
            for f in ['grid_electricity_kwh','dg_generated_kwh','solar_generated_kwh','diesel_cost_per_ltr','grid_per_kwh_cost_cumulative','dg_fuel_efficiency_kwh_per_ltr']:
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
                'total_grid_plus_dg_kwh': tmp.total_grid_plus_dg_kwh,
                'total_grid_dg_solar_kwh': tmp.total_grid_dg_solar_kwh,
                'total_cost_grid_mseb': tmp.total_cost_grid_mseb,
                'cost_per_kwh_dg': tmp.cost_per_kwh_dg,
                'cost_per_kwh_solar': tmp.cost_per_kwh_solar,
                'cost_savings_from_solar': tmp.cost_savings_from_solar,
            }
            suggestions.append({'index': idx, 'expected': expected})
        except Exception as e:
            suggestions.append({'index': idx, 'error': str(e)})
    return JsonResponse({'success': True, 'suggestions': suggestions})