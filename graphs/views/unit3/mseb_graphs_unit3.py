from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.db.models import Sum, Avg, Count, F
from datetime import datetime, timedelta, date
from unit3_forms.models.models_unit3 import MSEBDGPage1Entry, MSEBDGLog
import json
from decimal import Decimal


@require_http_methods(["GET", "POST"])
def mseb_graphs_unit3(request):
    """
    View for displaying MSEB unit-3 graphs with filters
    Graphs include:
    - No of MSEB powerfails (morning)
    - MSEB total power failure time
    - KVAH recorded
    - KWH recorded
    - PF calculated
    - CO2 Emissions from Grid consumption
    """
    
    # Handle AJAX requests for comparison feature
    action = request.GET.get('action') or request.POST.get('action')
    
    if action == 'get_available_entries':
        return _get_available_entries(request)
    elif action == 'get_comparison_data':
        return _get_comparison_data(request)
    
    # Get filter parameters
    start_date = request.GET.get('start_date') or request.POST.get('start_date')
    end_date = request.GET.get('end_date') or request.POST.get('end_date')
    time_period = request.GET.get('time_period', 'day') or request.POST.get('time_period', 'day')
    selected_graph = request.GET.get('graph', 'no_of_mseb_power_fails') or request.POST.get('graph', 'no_of_mseb_power_fails')
    
    # Default date range (last 30 days)
    if not end_date:
        end_date = datetime.now().date()
    else:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    if not start_date:
        start_date = end_date - timedelta(days=30)
    else:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    
    # Get data from database
    data = MSEBDGPage1Entry.objects.filter(
        date__range=[start_date, end_date]
    ).values('date').order_by('date')
    
    # Process data based on time period
    labels = []
    graph_data = {
        'no_of_mseb_power_fails': [],
        'mseb_total_power_failure_time': [],
        'kvah_recorded': [],
        'kwh_recorded': [],
        'pf_calculated': [],
        'co2_from_grid': []
    }
    
    if time_period == 'day':
        # Daily data
        data = MSEBDGPage1Entry.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')
        
        for entry in data:
            labels.append(entry.date.strftime('%Y-%m-%d'))
            graph_data['no_of_mseb_power_fails'].append(float(entry.no_of_mseb_power_fails_morning or 0))
            graph_data['mseb_total_power_failure_time'].append(float(entry.mseb_total_power_failure_time or 0))
            graph_data['kvah_recorded'].append(float(entry.kvah_recorded or 0))
            graph_data['kwh_recorded'].append(float(entry.kwh_recorded or 0))
            graph_data['pf_calculated'].append(float(entry.pf_calculated or 0))
            graph_data['co2_from_grid'].append(float(entry.co2_from_grid_tco2_mwh or 0))
    
    elif time_period == 'month':
        # Monthly aggregation
        data = MSEBDGPage1Entry.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'month': 'EXTRACT(MONTH FROM date)', 'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year', 'month').annotate(
            no_of_mseb_power_fails=Sum('no_of_mseb_power_fails_morning'),
            mseb_total_power_failure_time=Sum('mseb_total_power_failure_time'),
            kvah_recorded=Sum('kvah_recorded'),
            kwh_recorded=Sum('kwh_recorded'),
            pf_calculated=Avg('pf_calculated'),
            co2_from_grid=Avg('co2_from_grid_tco2_mwh')
        ).order_by('year', 'month')
        
        for entry in data:
            labels.append(f"{int(entry['month'])}/{int(entry['year'])}")
            graph_data['no_of_mseb_power_fails'].append(float(entry['no_of_mseb_power_fails'] or 0))
            graph_data['mseb_total_power_failure_time'].append(float(entry['mseb_total_power_failure_time'] or 0))
            graph_data['kvah_recorded'].append(float(entry['kvah_recorded'] or 0))
            graph_data['kwh_recorded'].append(float(entry['kwh_recorded'] or 0))
            graph_data['pf_calculated'].append(float(entry['pf_calculated'] or 0))
            graph_data['co2_from_grid'].append(float(entry['co2_from_grid'] or 0))
    
    elif time_period in ['quarter-1', 'quarter-2', 'quarter-3', 'quarter-4']:
        # Quarterly view - individual quarters
        quarter_months = {
            'quarter-1': [4, 5, 6],      # Q1: Apr-Jun
            'quarter-2': [7, 8, 9],      # Q2: Jul-Sep
            'quarter-3': [10, 11, 12],   # Q3: Oct-Dec
            'quarter-4': [1, 2, 3]       # Q4: Jan-Mar
        }
        
        target_months = quarter_months[time_period]
        all_entries = MSEBDGPage1Entry.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')
        
        # Filter entries by target quarter months
        quarters_by_year = {}
        for entry in all_entries:
            if entry.date.month in target_months:
                year = entry.date.year
                if year not in quarters_by_year:
                    quarters_by_year[year] = {
                        'no_of_mseb_power_fails': [],
                        'mseb_total_power_failure_time': [],
                        'kvah_recorded': [],
                        'kwh_recorded': [],
                        'pf_calculated': [],
                        'co2_from_grid': []
                    }
                
                quarters_by_year[year]['no_of_mseb_power_fails'].append(float(entry.no_of_mseb_power_fails_morning or 0))
                quarters_by_year[year]['mseb_total_power_failure_time'].append(float(entry.mseb_total_power_failure_time or 0))
                quarters_by_year[year]['kvah_recorded'].append(float(entry.kvah_recorded or 0))
                quarters_by_year[year]['kwh_recorded'].append(float(entry.kwh_recorded or 0))
                quarters_by_year[year]['pf_calculated'].append(float(entry.pf_calculated or 0))
                quarters_by_year[year]['co2_from_grid'].append(float(entry.co2_from_grid_tco2_mwh or 0))
        
        # Aggregate by year
        for year in sorted(quarters_by_year.keys()):
            labels.append(f"{time_period.replace('quarter-', 'Q')} {year}")
            graph_data['no_of_mseb_power_fails'].append(float(sum(quarters_by_year[year]['no_of_mseb_power_fails'])))
            graph_data['mseb_total_power_failure_time'].append(float(sum(quarters_by_year[year]['mseb_total_power_failure_time'])))
            graph_data['kvah_recorded'].append(float(sum(quarters_by_year[year]['kvah_recorded'])))
            graph_data['kwh_recorded'].append(float(sum(quarters_by_year[year]['kwh_recorded'])))
            avg_pf = sum(quarters_by_year[year]['pf_calculated']) / len(quarters_by_year[year]['pf_calculated']) if quarters_by_year[year]['pf_calculated'] else 0
            graph_data['pf_calculated'].append(float(avg_pf))
            avg_co2 = sum(quarters_by_year[year]['co2_from_grid']) / len(quarters_by_year[year]['co2_from_grid']) if quarters_by_year[year]['co2_from_grid'] else 0
            graph_data['co2_from_grid'].append(float(avg_co2))
    
    elif time_period == 'year':
        # Yearly aggregation
        data = MSEBDGPage1Entry.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year').annotate(
            no_of_mseb_power_fails=Sum('no_of_mseb_power_fails_morning'),
            mseb_total_power_failure_time=Sum('mseb_total_power_failure_time'),
            kvah_recorded=Sum('kvah_recorded'),
            kwh_recorded=Sum('kwh_recorded'),
            pf_calculated=Avg('pf_calculated'),
            co2_from_grid=Avg('co2_from_grid_tco2_mwh')
        ).order_by('year')
        
        for entry in data:
            labels.append(str(int(entry['year'])))
            graph_data['no_of_mseb_power_fails'].append(float(entry['no_of_mseb_power_fails'] or 0))
            graph_data['mseb_total_power_failure_time'].append(float(entry['mseb_total_power_failure_time'] or 0))
            graph_data['kvah_recorded'].append(float(entry['kvah_recorded'] or 0))
            graph_data['kwh_recorded'].append(float(entry['kwh_recorded'] or 0))
            graph_data['pf_calculated'].append(float(entry['pf_calculated'] or 0))
            graph_data['co2_from_grid'].append(float(entry['co2_from_grid'] or 0))
    
    # Get current selected graph data
    current_graph_data = graph_data.get(selected_graph, [])
    
    # Graph configurations
    graph_configs = {
        'no_of_mseb_power_fails': {
            'title': 'No of MSEB Power Fails (Morning)',
            'label': 'Power Fails Count',
            'color': '#FF6384'
        },
        'mseb_total_power_failure_time': {
            'title': 'MSEB Total Power Failure Time',
            'label': 'Failure Time (minutes)',
            'color': '#36A2EB'
        },
        'kvah_recorded': {
            'title': 'KVAH Recorded',
            'label': 'KVAH',
            'color': '#FFCE56'
        },
        'kwh_recorded': {
            'title': 'KWH Recorded',
            'label': 'KWH',
            'color': '#4BC0C0'
        },
        'pf_calculated': {
            'title': 'PF Calculated (Power Factor)',
            'label': 'Power Factor',
            'color': '#9966FF'
        },
        'co2_from_grid': {
            'title': 'CO2 Emissions from Grid Consumption',
            'label': 'tCO₂/MWh',
            'color': '#FF9F40'
        }
    }
    
    context = {
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'time_period': time_period,
        'selected_graph': selected_graph,
        'labels': json.dumps(labels),
        'current_graph_data': json.dumps(current_graph_data),
        'graph_config': graph_configs[selected_graph],
        'all_graphs': list(graph_configs.keys()),
        'graph_configs': graph_configs,
    }
    
    return render(request, 'unit3/mseb_graphs_unit3.html', context)


def _get_available_entries(request):
    """Fetch available entries for comparison based on type"""
    comparison_type = request.POST.get('comparison_type')
    entries = []
    
    if comparison_type == 'day':
        # Get all unique dates from database
        dates = MSEBDGPage1Entry.objects.values_list('date', flat=True).distinct().order_by('-date')
        entries = [{'value': str(d), 'label': d.strftime('%A, %B %d, %Y')} for d in dates]
        
    elif comparison_type == 'week':
        # Get weeks (ISO week numbers with year)
        from datetime import datetime
        all_entries = MSEBDGPage1Entry.objects.all().order_by('-date').values_list('date', flat=True)
        weeks = {}
        for d in all_entries:
            iso_year, iso_week, _ = d.isocalendar()
            week_key = f"{iso_year}-W{iso_week:02d}"
            if week_key not in weeks:
                week_start = datetime.strptime(f"{iso_year}-W{iso_week:02d}-1", "%Y-W%W-%w").date()
                weeks[week_key] = {
                    'value': week_key,
                    'label': f"Week {iso_week}, {iso_year} ({week_start.strftime('%b %d')} - {(week_start + timedelta(days=6)).strftime('%b %d')})"
                }
        entries = list(weeks.values())
        
    elif comparison_type == 'month':
        # Get all months with year
        all_entries = MSEBDGPage1Entry.objects.all().order_by('-date').values_list('date', flat=True)
        months = {}
        for d in all_entries:
            month_key = d.strftime('%Y-%m')
            if month_key not in months:
                months[month_key] = {
                    'value': month_key,
                    'label': d.strftime('%B %Y')
                }
        entries = list(months.values())
        
    elif comparison_type == 'quarter':
        # Get quarters (Q1/Q2/Q3/Q4)
        all_entries = MSEBDGPage1Entry.objects.all().order_by('-date').values_list('date', flat=True)
        quarters = {}
        for d in all_entries:
            quarter_num = (d.month - 1) // 3 + 1
            quarter_key = f"{d.year}-Q{quarter_num}"
            if quarter_key not in quarters:
                quarters[quarter_key] = {
                    'value': quarter_key,
                    'label': f"Q{quarter_num} {d.year}"
                }
        entries = list(quarters.values())
        
    elif comparison_type == 'year':
        # Get all years
        years = MSEBDGPage1Entry.objects.extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values_list('year', flat=True).distinct().order_by('-year')
        entries = [{'value': str(int(y)), 'label': str(int(y))} for y in years]
    
    return JsonResponse({'entries': entries})


def _get_comparison_data(request):
    """Fetch comparison data for selected entries"""
    try:
        comparison_entries_json = request.POST.get('comparison_entries', '[]')
        
        comparison_entries = json.loads(comparison_entries_json)
        comparison_data = []
        
        # Debug logging
        print(f"\n{'='*80}")
        print(f"DEBUG: Received {len(comparison_entries)} entries")
        for idx, entry in enumerate(comparison_entries):
            print(f"DEBUG Entry {idx}: type={entry.get('type')}, value={entry.get('value')}, graph={entry.get('graph')}, label={entry.get('label')}")
        
        # Graph label mapping
        graph_labels = {
            'no_of_mseb_power_fails': 'No of MSEB Power Fails (Morning)',
            'mseb_total_power_failure_time': 'MSEB Total Power Failure Time',
            'kvah_recorded': 'KVAH Recorded',
            'kwh_recorded': 'KWH Recorded',
            'pf_calculated': 'PF Calculated (Power Factor)',
            'co2_from_grid': 'CO2 Emissions from Grid (tCO₂/MWh)'
        }
        
        for entry_idx, entry in enumerate(comparison_entries):
            print(f"\n>>> PROCESSING ENTRY {entry_idx} <<<")
            entry_type = entry['type']
            entry_value = str(entry['value'])  # Ensure value is a string
            label = entry['label']
            graph_type = entry.get('graph', 'mseb_total_power_failure_time')
            graph_label = entry.get('graphLabel', graph_labels.get(graph_type, 'Unknown'))
            
            print(f"    Entry details: type='{entry_type}', value='{entry_value}', label='{label}', graph_type='{graph_type}'")
            
            data_value = 0
            
            if entry_type == 'day':
                print(f"    Processing as DAY entry...")
                try:
                    day_date = datetime.strptime(entry_value, '%Y-%m-%d').date()
                    print(f"    Parsed date: {day_date}")
                except (ValueError, AttributeError) as e:
                    print(f"    ERROR: Skipping invalid day format: {entry_value} - {e}")
                    continue
                    
                day_data = MSEBDGPage1Entry.objects.filter(date=day_date).first()
                if day_data:
                    data_value = float(_get_field_value(day_data, graph_type))
                    print(f"    Found data, value: {data_value}")
                else:
                    print(f"    No data found for this date")
                    
            elif entry_type == 'week':
                print(f"    Processing as WEEK entry...")
                try:
                    iso_year, iso_week = map(int, entry_value.split('-W'))
                    print(f"    Parsed week: year={iso_year}, week={iso_week}")
                except (ValueError, AttributeError) as e:
                    print(f"    ERROR: Skipping invalid week format: {entry_value} - {e}")
                    continue
                    
                week_start = datetime.strptime(f"{iso_year}-W{iso_week:02d}-1", "%Y-W%W-%w").date()
                week_end = week_start + timedelta(days=6)
                print(f"    Week range: {week_start} to {week_end}")
                
                week_entries = MSEBDGPage1Entry.objects.filter(
                    date__range=[week_start, week_end]
                )
                print(f"    Found {week_entries.count()} entries for this week")

                if graph_type in ['pf_calculated', 'co2_from_grid']:
                    aggregate = week_entries.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                else:
                    aggregate = week_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                print(f"    Aggregated value: {data_value}")
                    
            elif entry_type == 'month':
                print(f"    Processing as MONTH entry...")
                try:
                    if len(entry_value) == 7 and entry_value[4] == '-':
                        month_date = datetime.strptime(entry_value, '%Y-%m')
                        print(f"    Parsed as YYYY-MM format: {month_date}")
                    else:
                        month_date = datetime.strptime(entry_value, '%Y').replace(month=1)
                        print(f"    Parsed as YYYY format: {month_date}")
                except ValueError as e:
                    print(f"    ERROR: Skipping invalid month format: {entry_value} - {e}")
                    continue
                    
                month_start = month_date.replace(day=1)
                if month_date.month == 12:
                    month_end = month_date.replace(year=month_date.year + 1, month=1, day=1) - timedelta(days=1)
                else:
                    month_end = month_date.replace(month=month_date.month + 1, day=1) - timedelta(days=1)
                
                print(f"    Month range: {month_start} to {month_end}")
                
                month_entries = MSEBDGPage1Entry.objects.filter(
                    date__range=[month_start, month_end]
                )
                print(f"    Found {month_entries.count()} entries for this month")
                
                if graph_type in ['pf_calculated', 'co2_from_grid']:
                    aggregate = month_entries.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                    print(f"    Using AVG aggregation (ratio field)")
                else:
                    aggregate = month_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                    print(f"    Using SUM aggregation (count field)")
                
                print(f"    Aggregated value: {data_value}")
                    
            elif entry_type == 'quarter':
                print(f"    Processing as QUARTER entry...")
                try:
                    year, quarter = entry_value.split('-Q')
                    year = int(year)
                    quarter = int(quarter)
                    print(f"    Parsed quarter: year={year}, quarter={quarter}")
                except (ValueError, AttributeError) as e:
                    print(f"    ERROR: Skipping invalid quarter format: {entry_value} - {e}")
                    continue
                
                quarter_months = {
                    1: [4, 5, 6],
                    2: [7, 8, 9],
                    3: [10, 11, 12],
                    4: [1, 2, 3]
                }
                
                target_months = quarter_months[quarter]
                quarter_data = MSEBDGPage1Entry.objects.filter(
                    date__year=year if quarter in [1, 2, 3] else year,
                    date__month__in=target_months
                )
                print(f"    Target months: {target_months}, found {quarter_data.count()} entries")
                
                if graph_type in ['pf_calculated', 'co2_from_grid']:
                    aggregate = quarter_data.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                else:
                    aggregate = quarter_data.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                print(f"    Aggregated value: {data_value}")
                    
            elif entry_type == 'year':
                print(f"    Processing as YEAR entry...")
                try:
                    year = int(entry_value)
                    print(f"    Parsed year: {year}")
                except (ValueError, TypeError) as e:
                    print(f"    ERROR: Skipping invalid year format: {entry_value} - {e}")
                    continue
                    
                year_data = MSEBDGPage1Entry.objects.filter(date__year=year)
                print(f"    Found {year_data.count()} entries for this year")
                
                if graph_type in ['pf_calculated', 'co2_from_grid']:
                    aggregate = year_data.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                else:
                    aggregate = year_data.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                print(f"    Aggregated value: {data_value}")
            else:
                print(f"    ERROR: Unknown entry type: {entry_type}")
                continue
            
            print(f"    Final check: data_value={data_value}, condition result: {data_value >= 0 or data_value == 0}")
            if data_value >= 0 or data_value == 0:
                item = {
                    'label': label,
                    'value': data_value,
                    'graphLabel': graph_label,
                    'graph': graph_type,
                    'periodType': entry_type
                }
                comparison_data.append(item)
                print(f"    ✓ ADDED item - label={label}, value={data_value}, graph={graph_type}")
            else:
                print(f"    ✗ SKIPPED - value condition failed")
        
        print(f"\nDEBUG: Returning {len(comparison_data)} comparison_data items")
        print(f"{'='*80}\n")
        return JsonResponse({
            'success': True,
            'comparison_data': comparison_data
        })
    except Exception as e:
        import traceback
        print(f"ERROR: Exception in _get_comparison_data: {e}")
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


def _get_field_value(obj, field_name):
    """Get the value of a field from a model object"""
    field_mapping = {
        'no_of_mseb_power_fails': 'no_of_mseb_power_fails_morning',
        'mseb_total_power_failure_time': 'mseb_total_power_failure_time',
        'kvah_recorded': 'kvah_recorded',
        'kwh_recorded': 'kwh_recorded',
        'pf_calculated': 'pf_calculated',
        'co2_from_grid': 'co2_from_grid_tco2_mwh'
    }
    
    actual_field = field_mapping.get(field_name, field_name)
    return float(getattr(obj, actual_field, 0) or 0)


def _get_aggregated_field(field_name):
    """Get the appropriate aggregation function for a field"""
    field_mapping = {
        'no_of_mseb_power_fails': 'no_of_mseb_power_fails_morning',
        'mseb_total_power_failure_time': 'mseb_total_power_failure_time',
        'kvah_recorded': 'kvah_recorded',
        'kwh_recorded': 'kwh_recorded',
        'pf_calculated': 'pf_calculated',
        'co2_from_grid': 'co2_from_grid_tco2_mwh'
    }
    
    actual_field = field_mapping.get(field_name, field_name)
    if field_name in ['pf_calculated', 'co2_from_grid']:
        return Avg(actual_field)
    else:
        return Sum(actual_field)


# Field mapping for aggregations
field_mapping = {
    'no_of_mseb_power_fails': 'no_of_mseb_power_fails_morning',
    'mseb_total_power_failure_time': 'mseb_total_power_failure_time',
    'kvah_recorded': 'kvah_recorded',
    'kwh_recorded': 'kwh_recorded',
    'pf_calculated': 'pf_calculated',
    'co2_from_grid': 'co2_from_grid_tco2_mwh'
}

