from django.shortcuts import render
import json
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
import logging
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from ...models.models_unit3 import MSEBDGPage1Entry
from django.core.exceptions import ValidationError
from decimal import Decimal, InvalidOperation
from django.db import transaction
from datetime import datetime
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator

@ensure_csrf_cookie
def u3_mseb_p1(request):
    # Load data in pages to avoid browser hang with large datasets
    all_entries = MSEBDGPage1Entry.objects.all().order_by('-date')
    paginator = Paginator(all_entries, 100)  # 100 rows per page
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    entries = page_obj.object_list
    return render(request, 'unit-3/mseb_unit3.html', {
        "entries": entries,
        "page_obj": page_obj,
        "total_count": paginator.count,
        "total_pages": paginator.num_pages,
        "current_page": int(page_number)
    })


@require_POST
def u3_mseb_p1_get_entries(request):
    """API endpoint to get entries as JSON for pagination"""
    try:
        page = int(request.POST.get('page', 1))
    except:
        page = 1
    
    all_entries = MSEBDGPage1Entry.objects.all().order_by('-date')
    paginator = Paginator(all_entries, 100)
    page_obj = paginator.get_page(page)
    
    entries_data = []
    for entry in page_obj.object_list:
        entries_data.append({
            'id': entry.id,
            'date': entry.date.isoformat() if entry.date else '',
            'financial_year': entry.financial_year,
            'factory_status': entry.factory_status,
            'kvah_mseb_morning': entry.kvah_mseb_morning,
            'kwh_mseb_morning': entry.kwh_mseb_morning,
            'no_of_mseb_power_fails_morning': entry.no_of_mseb_power_fails_morning,
            'mseb_total_power_failure_time': entry.mseb_total_power_failure_time,
            'kvah_recorded': entry.kvah_recorded,
            'kwh_recorded': entry.kwh_recorded,
            'pf_calculated': str(entry.pf_calculated) if entry.pf_calculated else None,
            'co2_from_grid_tco2_mwh': str(entry.co2_from_grid_tco2_mwh) if entry.co2_from_grid_tco2_mwh else None,
            'remark': entry.remark,
        })
    
    return JsonResponse({
        'success': True,
        'entries': entries_data,
        'current_page': page,
        'total_pages': paginator.num_pages,
        'total_count': paginator.count,
        'has_next': page_obj.has_next(),
        'has_previous': page_obj.has_previous(),
    })



@require_POST
def u3_mseb_p1_save_row(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
        print('u3_mseb_p1_save_row payload:', data)
    except Exception:
        print('u3_mseb_p1_save_row invalid JSON raw body:', request.body)
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    try:
        if row_id:
            obj = get_object_or_404(MSEBDGPage1Entry, pk=row_id)
        else:
            obj = MSEBDGPage1Entry()

        if data.get('date'):
            try:
                obj.date = datetime.fromisoformat(data.get('date')).date() if isinstance(data.get('date'), str) else data.get('date')
            except Exception:
                obj.date = data.get('date')
        if 'financial_year' in data:
            obj.financial_year = data.get('financial_year') or ''
        if 'factory_status' in data:
            obj.factory_status = data.get('factory_status') or 'working'

        # numeric coercion (use helper below)
        def _coerce_numeric(obj, data):
            int_fields = ['kvah_mseb_morning','kvah_recorded','kwh_mseb_morning','kwh_recorded','no_of_mseb_power_fails_morning','mseb_total_power_failure_time']
            dec_fields = ['pf_calculated','co2_from_grid_tco2_mwh']
            for f in int_fields:
                v = data.get(f)
                if v is None or v == '':
                    setattr(obj, f, None)
                else:
                    try:
                        iv = int(round(float(v)))
                        setattr(obj, f, iv)
                    except Exception:
                        print(f'u3_mseb_p1_save_row: failed to coerce int for field {f} value {v}')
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
                        print(f'u3_mseb_p1_save_row: failed to coerce Decimal for field {f} value {v}')
                        setattr(obj, f, None)

        _coerce_numeric(obj, data)

        obj.remark = data.get('remark', '')
        # No auto computation - fields are set from payload
        obj.full_clean()
        obj.save()

        return JsonResponse({'success': True, 'id': obj.id})
    except ValidationError as e:
        print('u3_mseb_p1_save_row validation error:', e.message_dict)
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        print('u3_mseb_p1_save_row exception:', str(e))
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@require_POST
def u3_mseb_p1_delete_row(request):
    # parse request
    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    row_id = data.get('id')
    if not row_id:
        return JsonResponse({'success': False, 'error': 'Missing id'}, status=400)

    # fetch object
    try:
        obj = get_object_or_404(MSEBDGPage1Entry, pk=row_id)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

    deleted_date = obj.date
    # delete inside a transaction
    try:
        with transaction.atomic():
            obj.delete()
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

    # No recompute after delete
    try:
        prev = MSEBDGPage1Entry.objects.filter(date__lt=deleted_date).order_by('-date').first()
        if prev:
            # No computation, just return current values
            prev_updated = {
                'id': prev.id,
                'kvah_recorded': prev.kvah_recorded,
                'kwh_recorded': prev.kwh_recorded,
                'pf_calculated': str(prev.pf_calculated) if prev.pf_calculated is not None else None,
                'co2_from_grid_tco2_mwh': str(prev.co2_from_grid_tco2_mwh) if prev.co2_from_grid_tco2_mwh is not None else None,
            }
    except Exception:
        logging.getLogger(__name__).exception('Error fetching prev after delete')

    resp = {'success': True}
    if prev_updated:
        resp['prev_updated'] = prev_updated
    return JsonResponse(resp)


@require_POST
def u3_mseb_p1_bulk_save(request):
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        logging.getLogger(__name__).exception('Invalid JSON in bulk save; raw body: %s', request.body)
        print('u3_mseb_p1_bulk_save invalid JSON raw body:', request.body)
        return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
    logging.getLogger(__name__).info('Bulk save payload received: %s', payload if isinstance(payload, dict) else str(payload)[:1000])
    print('u3_mseb_p1_bulk_save payload:', payload)
    rows = payload.get('rows')
    if not isinstance(rows, list):
        logging.getLogger(__name__).warning('Bulk save called without rows list; payload: %s', payload)
        print('u3_mseb_p1_bulk_save missing rows list; payload:', payload)
        return JsonResponse({'success': False, 'error': 'Missing rows list'}, status=400)
    created_map = []
    errors = []
    fields = ['kvah_mseb_morning','kvah_recorded','kwh_mseb_morning','kwh_recorded','pf_calculated','co2_from_grid_tco2_mwh','no_of_mseb_power_fails_morning','mseb_total_power_failure_time']

    # Parse payload into model instances (coercing numeric fields)
    payload_objs = []  # list of tuples (index, obj, was_new)
    payload_pks = []
    for idx, data in enumerate(rows):
        try:
            row_id = data.get('id')
            was_new = not bool(row_id)
            if row_id:
                obj = MSEBDGPage1Entry.objects.get(pk=row_id)
            else:
                obj = MSEBDGPage1Entry()
            if data.get('date'):
                obj.date = data.get('date')
            if 'financial_year' in data:
                obj.financial_year = data.get('financial_year') or ''
            if 'factory_status' in data:
                obj.factory_status = data.get('factory_status') or 'working'
            # coerce numeric fields
            int_fields = ['kvah_mseb_morning','kvah_recorded','kwh_mseb_morning','kwh_recorded','no_of_mseb_power_fails_morning','mseb_total_power_failure_time']
            dec_fields = ['pf_calculated','co2_from_grid_tco2_mwh']
            for f in int_fields:
                v = data.get(f)
                if v is None or v == '':
                    setattr(obj, f, None)
                else:
                    try:
                        iv = int(round(float(v)))
                        setattr(obj, f, iv)
                    except Exception:
                        print(f'u3_mseb_p1_bulk_save: failed to coerce int for field {f} value {v} at index {idx}')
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
                        print(f'u3_mseb_p1_bulk_save: failed to coerce Decimal for field {f} value {v} at index {idx}')
                        setattr(obj, f, None)
            obj.remark = data.get('remark', '')
            payload_objs.append((idx, obj, was_new))
            if row_id:
                try:
                    payload_pks.append(int(row_id))
                except Exception:
                    pass
        except ValidationError as e:
            logging.getLogger(__name__).warning('Validation error parsing bulk save row %s: %s', idx, e.message_dict)
            errors.append({'index': idx, 'error': e.message_dict})
        except Exception as e:
            logging.getLogger(__name__).exception('Exception parsing bulk row %s: %s', idx, e)
            errors.append({'index': idx, 'error': str(e)})

    if errors:
        logging.getLogger(__name__).warning('Bulk save parsing completed with errors: %s', errors)
        return JsonResponse({'success': False, 'error': errors}, status=400)

    # No auto computation - fields are set from payload

    # Payload-aware validation: combine DB rows (excluding updated PKs) and payload rows
    try:
        db_rows_qs = MSEBDGPage1Entry.objects.all()
        if payload_pks:
            db_rows_qs = db_rows_qs.exclude(pk__in=payload_pks)
        db_rows = list(db_rows_qs.values('id', 'date', 'kvah_mseb_morning', 'kwh_mseb_morning'))

        combined = []
        for d in db_rows:
            combined.append({'date': d['date'], 'kvah': d['kvah_mseb_morning'], 'kwh': d['kwh_mseb_morning'], 'source': 'db', 'pk': d['id']})
        for idx, obj, was_new in payload_objs:
            combined.append({'date': obj.date, 'kvah': obj.kvah_mseb_morning, 'kwh': obj.kwh_mseb_morning, 'source': 'payload', 'idx': idx, 'obj': obj})

        combined.sort(key=lambda x: (x['date'] or datetime.min))

        # Validate each payload item against neighbors in the combined list
        for pos, item in enumerate(combined):
            if item.get('source') != 'payload':
                continue
            idx = item['idx']
            obj = item['obj']
            prev = None
            next_row = None
            for p in range(pos-1, -1, -1):
                if combined[p].get('date') is not None:
                    prev = combined[p]
                    break
            for n in range(pos+1, len(combined)):
                if combined[n].get('date') is not None:
                    next_row = combined[n]
                    break
            if not obj.reset:
                if prev and prev.get('kvah') is not None and obj.kvah_mseb_morning is not None and obj.kvah_mseb_morning < prev.get('kvah'):
                    errors.append({'index': idx, 'error': {'kvah_mseb_morning': ['KVAH recorded must be >= previous row or Reset must be checked']}})
                if prev and prev.get('kwh') is not None and obj.kwh_mseb_morning is not None and obj.kwh_mseb_morning < prev.get('kwh'):
                    errors.append({'index': idx, 'error': {'kwh_mseb_morning': ['KWH recorded must be >= previous row or Reset must be checked']}})
                if next_row and next_row.get('kvah') is not None and obj.kvah_mseb_morning is not None and obj.kvah_mseb_morning > next_row.get('kvah'):
                    errors.append({'index': idx, 'error': {'kvah_mseb_morning': ['KVAH recorded must be <= next row']}})
                if next_row and next_row.get('kwh') is not None and obj.kwh_mseb_morning is not None and obj.kwh_mseb_morning > next_row.get('kwh'):
                    errors.append({'index': idx, 'error': {'kwh_mseb_morning': ['KWH recorded must be <= next row']}})
    except Exception:
        # fallback: let model validators catch issues during save
        pass

    if errors:
        logging.getLogger(__name__).warning('Bulk save completed with errors: %s', errors)
        print('u3_mseb_p1_bulk_save errors:', errors)
        return JsonResponse({'success': False, 'error': errors}, status=400)

    # Persist all payload objects transactionally
    try:
        with transaction.atomic():
            for idx, obj, was_new in payload_objs:
                obj.full_clean()
                obj.save()
                if was_new:
                    created_map.append({'temp_index': idx, 'id': obj.id})
    except ValidationError as e:
        logging.getLogger(__name__).warning('Validation error on bulk save during save: %s', e.message_dict)
        return JsonResponse({'success': False, 'error': e.message_dict}, status=400)
    except Exception as e:
        logging.getLogger(__name__).exception('Exception saving bulk rows: %s', e)
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'success': True, 'created_map': created_map})


@require_POST
def u3_mseb_p1_validate_rows(request):
    """Validate a list of rows (payload-aware) and return suggested expected recorded values.

    Request JSON: { rows: [ { id?, date, kvah_mseb_morning, kwh_mseb_morning, ... }, ... ] }
    Response: { success: True, suggestions: [ { index, expected_kvah_recorded, expected_kwh_recorded } ] }
    """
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

    # load DB rows excluding those updated in payload
    db_qs = MSEBDGPage1Entry.objects.all()
    if payload_pks:
        db_qs = db_qs.exclude(pk__in=payload_pks)
    db_rows = list(db_qs.values('date', 'kvah_mseb_morning', 'kwh_mseb_morning'))

    # build combined list
    combined = []
    for d in db_rows:
        combined.append({'date': d['date'], 'kvah': d['kvah_mseb_morning'], 'kwh': d['kwh_mseb_morning'], 'source': 'db'})
    for idx, r in enumerate(rows):
        # coerce mornings to numbers where possible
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
    # compute expected recorded values: (nextMorning - morning) * 10 when both present
    for pos, item in enumerate(combined):
        if item.get('source') != 'payload':
            continue
        idx = item['idx']
        # find next with date
        next_row = None
        for n in range(pos+1, len(combined)):
            if combined[n].get('date') is not None:
                next_row = combined[n]
                break
        if next_row and item.get('kvah') is not None and next_row.get('kvah') is not None:
            expected_kvah = max(0, (next_row['kvah'] - item['kvah']) * 10)
        else:
            expected_kvah = None
        if next_row and item.get('kwh') is not None and next_row.get('kwh') is not None:
            expected_kwh = max(0, (next_row['kwh'] - item['kwh']) * 10)
        else:
            expected_kwh = None
        if expected_kvah is not None or expected_kwh is not None:
            suggestions.append({'index': idx, 'expected_kvah_recorded': expected_kvah, 'expected_kwh_recorded': expected_kwh})

    return JsonResponse({'success': True, 'suggestions': suggestions})