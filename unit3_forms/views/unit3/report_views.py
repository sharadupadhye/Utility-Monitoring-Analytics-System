from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from datetime import datetime
from unit3_forms.models.models_unit3 import DG_unit3_model, ReportSettings
from unit3_forms.models.models_unit4 import DG_unit4_model


def format_decimal_to_hhmm(decimal_hours):
    """Convert decimal hours to HH:MM format."""
    if decimal_hours is None:
        return '-'
    
    try:
        # Handle zero values
        if float(decimal_hours) == 0:
            return '00:00'
            
        hours = int(decimal_hours)
        minutes = int((decimal_hours - hours) * 60)
        return f"{hours:02d}:{minutes:02d}"
    except (ValueError, TypeError):
        return '-'


def calculate_diff(current_value, previous_value):
    """Calculate difference between current and previous values."""
    if current_value is None or previous_value is None:
        return '-'
    
    try:
        diff = float(current_value) - float(previous_value)
        if diff == 0:
            return '0.00'
        return f"{diff:.2f}"
    except (ValueError, TypeError):
        return '-'


def get_available_years(request):
    """Return available financial years from DG data."""
    # Get unique years from both unit3 and unit4 DG models
    unit3_years = set(DG_unit3_model.objects.values_list('date__year', flat=True).distinct())
    unit4_years = set(DG_unit4_model.objects.values_list('date__year', flat=True).distinct())
    
    all_years = sorted(list(unit3_years.union(unit4_years)), reverse=True)
    
    # Format as financial years (YYYY-YY)
    financial_years = []
    for year in all_years:
        next_year = str(year + 1)[-2:]  # Get last 2 digits of next year
        financial_years.append({
            'value': str(year),
            'label': f'{year}-{next_year}'
        })
    
    return JsonResponse({'success': True, 'years': financial_years})


def get_report_settings(request):
    """Return saved report settings."""
    settings = ReportSettings.objects.first()
    if not settings:
        return JsonResponse({'success': True, 'settings': None})
    return JsonResponse({'success': True, 'settings': {
        'unit_cost': str(settings.unit_cost) if settings.unit_cost is not None else '',
        'q1_start_day': settings.q1_start_day or '',
        'q1_start_month': settings.q1_start_month or '',
        'q1_end_day': settings.q1_end_day or '',
        'q1_end_month': settings.q1_end_month or '',
        'q2_start_day': settings.q2_start_day or '',
        'q2_start_month': settings.q2_start_month or '',
        'q2_end_day': settings.q2_end_day or '',
        'q2_end_month': settings.q2_end_month or '',
        'q3_start_day': settings.q3_start_day or '',
        'q3_start_month': settings.q3_start_month or '',
        'q3_end_day': settings.q3_end_day or '',
        'q3_end_month': settings.q3_end_month or '',
        'q4_start_day': settings.q4_start_day or '',
        'q4_start_month': settings.q4_start_month or '',
        'q4_end_day': settings.q4_end_day or '',
        'q4_end_month': settings.q4_end_month or '',
    }})


@require_POST
def save_unit_cost(request):
    unit_cost = request.POST.get('unit_cost')
    if unit_cost is None:
        return JsonResponse({'success': False, 'error': 'Missing unit cost'}, status=400)

    try:
        unit_cost_value = float(unit_cost)
    except (ValueError, TypeError):
        return JsonResponse({'success': False, 'error': 'Invalid unit cost'}, status=400)

    settings, _ = ReportSettings.objects.get_or_create(pk=1)
    settings.unit_cost = unit_cost_value
    settings.save()
    return JsonResponse({'success': True, 'message': 'Unit cost saved'})


@require_POST
def save_quarter_dates(request):
    quarters = ['q1', 'q2', 'q3', 'q4']
    data = {}
    
    for q in quarters:
        start_day = request.POST.get(f'{q}_start_day')
        start_month = request.POST.get(f'{q}_start_month')
        end_day = request.POST.get(f'{q}_end_day')
        end_month = request.POST.get(f'{q}_end_month')
        
        if not all([start_day, start_month, end_day, end_month]):
            return JsonResponse({'success': False, 'error': f'All fields for {q.upper()} are required'}, status=400)
        
        try:
            data[f'{q}_start_day'] = int(start_day)
            data[f'{q}_start_month'] = int(start_month)
            data[f'{q}_end_day'] = int(end_day)
            data[f'{q}_end_month'] = int(end_month)
        except (ValueError, TypeError):
            return JsonResponse({'success': False, 'error': f'Invalid day or month value for {q.upper()}'}, status=400)
        
        if not (1 <= data[f'{q}_start_day'] <= 31 and 1 <= data[f'{q}_end_day'] <= 31 and 1 <= data[f'{q}_start_month'] <= 12 and 1 <= data[f'{q}_end_month'] <= 12):
            return JsonResponse({'success': False, 'error': f'Day must be 1-31 and month must be 1-12 for {q.upper()}'}, status=400)
    
    settings, _ = ReportSettings.objects.get_or_create(pk=1)
    for key, value in data.items():
        setattr(settings, key, value)
    settings.save()
    return JsonResponse({'success': True, 'message': 'Quarter dates saved'})


def report(request):
    """Render the report page with optional data filtering."""
    settings = ReportSettings.objects.first()
    context = {
        'unit_cost': settings.unit_cost if settings else None,
    }
    return render(request, 'unit-3/report.html', context)


def build_report_rows(start_date, end_date):
    unit3_data = DG_unit3_model.objects.filter(
        date__gte=start_date,
        date__lte=end_date
    ).order_by('date')
    unit4_data = DG_unit4_model.objects.filter(
        date__gte=start_date,
        date__lte=end_date
    ).order_by('date')

    all_dates = sorted({entry.date for entry in unit3_data} | {entry.date for entry in unit4_data})

    prev_values = {
        'u3_dg1_kwh': None,
        'u3_dg2_kwh': None,
        'u4_dg1_kwh': None,
        'u4_dg2_kwh': None,
    }

    table_data = []
    for i, date in enumerate(all_dates, start=1):
        u3_entry = unit3_data.filter(date=date).first()
        u4_entry = unit4_data.filter(date=date).first()

        u3_dg1_kwh = u3_entry.dg1_diesel_till_date if u3_entry and u3_entry.dg1_diesel_till_date else None
        u3_dg2_kwh = u3_entry.dg2_diesel_till_date if u3_entry and u3_entry.dg2_diesel_till_date else None
        u4_dg1_kwh = u4_entry.dg1_diesel_till_date if u4_entry and u4_entry.dg1_diesel_till_date else None
        u4_dg2_kwh = u4_entry.dg2_diesel_till_date if u4_entry and u4_entry.dg2_diesel_till_date else None

        u3_dg1_diff = calculate_diff(u3_dg1_kwh, prev_values['u3_dg1_kwh'])
        u3_dg2_diff = calculate_diff(u3_dg2_kwh, prev_values['u3_dg2_kwh'])
        u4_dg1_diff = calculate_diff(u4_dg1_kwh, prev_values['u4_dg1_kwh'])
        u4_dg2_diff = calculate_diff(u4_dg2_kwh, prev_values['u4_dg2_kwh'])

        prev_values['u3_dg1_kwh'] = u3_dg1_kwh
        prev_values['u3_dg2_kwh'] = u3_dg2_kwh
        prev_values['u4_dg1_kwh'] = u4_dg1_kwh
        prev_values['u4_dg2_kwh'] = u4_dg2_kwh

        row = {
            'sr_no': i,
            'date': date.strftime('%d-%m-%Y'),
            'u3_dg1_kwh': u3_dg1_kwh if u3_dg1_kwh is not None else '-',
            'u3_dg1_diff': u3_dg1_diff,
            'u3_dg1_runhours': format_decimal_to_hhmm(u3_entry.dg1_daily_runhour_diesel_available_ltr) if u3_entry else '-',
            'u3_dg2_kwh': u3_dg2_kwh if u3_dg2_kwh is not None else '-',
            'u3_dg2_diff': u3_dg2_diff,
            'u3_dg2_runhours': format_decimal_to_hhmm(u3_entry.dg2_daily_runhour_diesel_available_ltr) if u3_entry else '-',
            'u4_dg1_kwh': u4_dg1_kwh if u4_dg1_kwh is not None else '-',
            'u4_dg1_diff': u4_dg1_diff,
            'u4_dg1_runhours': format_decimal_to_hhmm(u4_entry.dg1_daily_runhour_diesel_available_ltr) if u4_entry else '-',
            'u4_dg2_kwh': u4_dg2_kwh if u4_dg2_kwh is not None else '-',
            'u4_dg2_diff': u4_dg2_diff,
            'u4_dg2_runhours': format_decimal_to_hhmm(u4_entry.dg2_daily_runhour_diesel_available_ltr) if u4_entry else '-',
        }
        table_data.append(row)

    return table_data


def get_unit_cost():
    settings = ReportSettings.objects.first()
    return float(settings.unit_cost) if settings and settings.unit_cost else 0.0


def get_report_data(request):
    """API endpoint to fetch report data based on date range."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    start_date_str = request.POST.get('start_date')
    end_date_str = request.POST.get('end_date')

    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Invalid date format'}, status=400)

    table_data = build_report_rows(start_date, end_date)
    unit_cost = get_unit_cost()

    return JsonResponse({'success': True, 'data': table_data, 'unit_cost': unit_cost})
