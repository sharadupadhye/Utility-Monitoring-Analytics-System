from django.shortcuts import render, get_object_or_404
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from ...models.models_unit3 import MSEBBillUnit3Model
from django.core.exceptions import ValidationError
from decimal import Decimal
from django.db import transaction
from django.views.decorators.csrf import ensure_csrf_cookie
from django.core.paginator import Paginator


@ensure_csrf_cookie
def mseb_bill_unit3(request):
    # Load data in pages to avoid browser hang with large datasets
    all_entries = MSEBBillUnit3Model.objects.all().order_by('-date')
    paginator = Paginator(all_entries, 100)  # 100 rows per page
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    entries = page_obj.object_list
    return render(request, 'unit-3/mseb_bill_unit3.html', {
        "entries": entries,
        "page_obj": page_obj,
        "total_count": paginator.count,
        "total_pages": paginator.num_pages,
        "current_page": int(page_number)
    })


@require_POST
def mseb_bill_unit3_save_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    try:
        if row_id:
            obj = get_object_or_404(MSEBBillUnit3Model, pk=row_id)
        else:
            obj = MSEBBillUnit3Model()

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

        dec_fields = ['per_unit_cost','recorded_kwh','recorded_kvah','pf','contract_demand_kva','billed_demand_kva','max_demand_kw','max_demand_kva','total_bill','per_unit_mseb_cost_direct','per_unit_mseb_cost_cumulative','demand_charges_per_kva','levied_demand_charges','extra_demand_charges_paid','remark']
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
def mseb_bill_unit3_delete_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    if not row_id:
        return JsonResponse({'success': False, 'error': 'Missing id'}, status=400)
    try:
        obj = get_object_or_404(MSEBBillUnit3Model, pk=row_id)
        obj.delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def mseb_bill_unit3_bulk_save(request):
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
                obj = MSEBBillUnit3Model.objects.get(pk=rid)
                was_new = False
            else:
                obj = MSEBBillUnit3Model()
                was_new = True
            if data.get('date'):
                obj.date = data.get('date')
            obj.financial_year = data.get('financial_year','')
            obj.factory_status = data.get('factory_status','working')
            for f in ['per_unit_cost','recorded_kwh','recorded_kvah','pf','contract_demand_kva','billed_demand_kva','max_demand_kw','max_demand_kva','total_bill','per_unit_mseb_cost_direct','per_unit_mseb_cost_cumulative','demand_charges_per_kva','levied_demand_charges','extra_demand_charges_paid']:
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
def mseb_bill_unit3_validate_rows(request):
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
            tmp = MSEBBillUnit3Model()
            if data.get('date'):
                tmp.date = data.get('date')
            tmp.financial_year = data.get('financial_year','')
            tmp.factory_status = data.get('factory_status','working')
            for f in ['per_unit_cost','recorded_kwh','recorded_kvah','pf','contract_demand_kva','billed_demand_kva','max_demand_kw','max_demand_kva','total_bill','per_unit_mseb_cost_direct','per_unit_mseb_cost_cumulative','demand_charges_per_kva','levied_demand_charges','extra_demand_charges_paid']:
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
                'billed_demand_kva': tmp.billed_demand_kva,
            }
            suggestions.append({'index': idx, 'expected': expected})
        except Exception as e:
            suggestions.append({'index': idx, 'error': str(e)})
    return JsonResponse({'success': True, 'suggestions': suggestions})


