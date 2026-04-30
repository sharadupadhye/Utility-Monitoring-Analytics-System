from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.db import transaction
from django.core.exceptions import ValidationError
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json

from ...models.models_unit4 import MSEBDGPage1EntryUnit4

@ensure_csrf_cookie
def unit4(request):
    entries = MSEBDGPage1EntryUnit4.objects.all().order_by('-date')
    return render(request, 'unit-4/mseb_unit4.html', {'entries': entries})

@ensure_csrf_cookie
def u4_mseb_p1(request):
    return unit4(request)


def _coerce_numeric_to_obj(obj, data):
    int_fields = ['kvah_mseb_morning', 'kvah_recorded', 'kwh_mseb_morning', 'kwh_recorded', 'no_of_mseb_power_fails_morning']
    dec_fields = ['pf_calculated', 'co2_from_grid_tco2_mwh']
    for f in int_fields:
        v = data.get(f)
        if v is None or v == '':
            setattr(obj, f, None)
        else:
            try:
                iv = int(round(float(v)))
                setattr(obj, f, iv)
            except Exception:
                setattr(obj, f, None)
    for f in dec_fields:
        v = data.get(f)
        if v is None or v == '':
            setattr(obj, f, None)
        else:
            try:
                dv = Decimal(str(v))
                setattr(obj, f, dv)
            except (InvalidOperation, Exception):
                setattr(obj, f, None)


@require_POST
def u4_mseb_p1_save_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    row_id = data.get('id')
    try:
        if row_id:
            obj = get_object_or_404(MSEBDGPage1EntryUnit4, pk=row_id)
        else:
            obj = MSEBDGPage1EntryUnit4()

        if data.get('date'):
            try:
                obj.date = datetime.fromisoformat(data.get('date')).date() if isinstance(data.get('date'), str) else data.get('date')
            except Exception:
                obj.date = data.get('date')

        if 'financial_year' in data:
            obj.financial_year = data.get('financial_year') or ''
        if 'factory_status' in data:
            obj.factory_status = data.get('factory_status') or 'working'

        _coerce_numeric_to_obj(obj, data)

        obj.remark = data.get('remark', '')
        obj.full_clean()
        obj.save()

        return JsonResponse({'success': True, 'id': obj.id})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def u4_mseb_p1_delete_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    row_id = data.get('id')
    if not row_id:
        return JsonResponse({'success': False, 'error': 'Missing id'}, status=400)

    obj = get_object_or_404(MSEBDGPage1EntryUnit4, pk=row_id)
    deleted_date = obj.date

    try:
        with transaction.atomic():
            obj.delete()
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

    resp = {'success': True}
    try:
        prev = MSEBDGPage1EntryUnit4.objects.filter(date__lt=deleted_date).order_by('-date').first()
        if prev:
            resp['prev_updated'] = {
                'id': prev.id,
                'kvah_recorded': prev.kvah_recorded,
                'kwh_recorded': prev.kwh_recorded,
                'pf_calculated': str(prev.pf_calculated) if prev.pf_calculated is not None else None,
                'co2_from_grid_tco2_mwh': str(prev.co2_from_grid_tco2_mwh) if prev.co2_from_grid_tco2_mwh is not None else None,
            }
    except Exception:
        pass

    return JsonResponse(resp)


@require_POST
def u4_mseb_p1_bulk_save(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    rows = payload.get('rows')
    if not isinstance(rows, list):
        return JsonResponse({'success': False, 'error': 'Missing rows list'}, status=400)

    created_map = []
    errors = []
    payload_objs = []
    payload_pks = []

    for idx, data in enumerate(rows):
        try:
            row_id = data.get('id')
            was_new = not bool(row_id)
            obj = MSEBDGPage1EntryUnit4.objects.get(pk=row_id) if row_id else MSEBDGPage1EntryUnit4()

            if data.get('date'):
                obj.date = data.get('date')
            if 'financial_year' in data:
                obj.financial_year = data.get('financial_year') or ''
            if 'factory_status' in data:
                obj.factory_status = data.get('factory_status') or 'working'

            _coerce_numeric_to_obj(obj, data)
            obj.remark = data.get('remark', '')

            payload_objs.append((idx, obj, was_new))
            if row_id:
                try:
                    payload_pks.append(int(row_id))
                except Exception:
                    pass
        except ValidationError as e:
            errors.append({'index': idx, 'error': e.message_dict})
        except Exception as e:
            errors.append({'index': idx, 'error': str(e)})

    if errors:
        return JsonResponse({'success': False, 'error': errors}, status=400)

    try:
        with transaction.atomic():
            for idx, obj, was_new in payload_objs:
                obj.full_clean()
                obj.save()
                if was_new:
                    created_map.append({'temp_index': idx, 'id': obj.id})
    except ValidationError as e:
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'success': True, 'created_map': created_map})


@require_POST
def u4_mseb_p1_validate_rows(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)

    rows = payload.get('rows')
    if not isinstance(rows, list):
        return JsonResponse({'success': False, 'error': 'Missing rows list'}, status=400)

    try:
        payload_pks = [int(r.get('id')) for r in rows if r.get('id')]
    except Exception:
        payload_pks = []

    db_qs = MSEBDGPage1EntryUnit4.objects.all()
    if payload_pks:
        db_qs = db_qs.exclude(pk__in=payload_pks)
    db_rows = list(db_qs.values('date', 'kvah_mseb_morning', 'kwh_mseb_morning'))

    combined = []
    for d in db_rows:
        combined.append({'date': d['date'], 'kvah': d['kvah_mseb_morning'], 'kwh': d['kwh_mseb_morning'], 'source': 'db'})

    for idx, r in enumerate(rows):
        try:
            kvah = None if r.get('kvah_mseb_morning') in (None, '') else int(round(float(r.get('kvah_mseb_morning'))))
        except Exception:
            kvah = None
        try:
            kwh = None if r.get('kwh_mseb_morning') in (None, '') else int(round(float(r.get('kwh_mseb_morning'))))
        except Exception:
            kwh = None

        combined.append({'date': r.get('date'), 'kvah': kvah, 'kwh': kwh, 'source': 'payload', 'idx': idx})

    combined.sort(key=lambda x: (x['date'] or datetime.min))
    suggestions = []

    for pos, item in enumerate(combined):
        if item.get('source') != 'payload':
            continue
        idx = item['idx']
        next_row = None
        for n in range(pos + 1, len(combined)):
            if combined[n].get('date') is not None:
                next_row = combined[n]
                break

        expected_kvah = None
        expected_kwh = None
        if next_row and item.get('kvah') is not None and next_row.get('kvah') is not None:
            expected_kvah = max(0, (next_row['kvah'] - item['kvah']) * 10)
        if next_row and item.get('kwh') is not None and next_row.get('kwh') is not None:
            expected_kwh = max(0, (next_row['kwh'] - item['kwh']) * 10)

        if expected_kvah is not None or expected_kwh is not None:
            suggestions.append({'index': idx, 'expected_kvah_recorded': expected_kvah, 'expected_kwh_recorded': expected_kwh})

    return JsonResponse({'success': True, 'suggestions': suggestions})