from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.db.models import Sum, Avg, Count, F
from datetime import datetime, timedelta, date
from unit3_forms.models.models_unit3 import UtilityRunHoursUnit3Model
import json
from decimal import Decimal


@require_http_methods(["GET", "POST"])
def utility_run_hours_graphs_unit3(request):
    """
    View for displaying Utility Run Hours unit-3 graphs with filters
    Graphs include:
    - DG-01
    - DG-02
    - Air Compressor-01
    - Air Compressor-02
    - Chiller Compressor-1
    - Chiller Compressor-2
    - CW Pump-1
    - CW Pump-2
    - DG-01 Units
    - DG-02 Units
    - AC-01 Units
    - AC-02 Units
    - Chiller1 Units
    - Chiller2 Units
    - CW1 Units
    - CW2 Units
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
    selected_graph = request.GET.get('graph', 'dg01_a') or request.POST.get('graph', 'dg01_a')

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
    data = UtilityRunHoursUnit3Model.objects.filter(
        date__range=[start_date, end_date]
    ).values('date').order_by('date')

    # Process data based on time period
    labels = []
    graph_data = {
        'dg01_a': [],
        'dg02_a': [],
        'ac01_a': [],
        'ac02_a': [],
        'chiller1_a': [],
        'chiller2_a': [],
        'cw1_a': [],
        'cw2_a': [],
        'dg01_a_units': [],
        'dg02_a_units': [],
        'ac01_a_units': [],
        'ac02_a_units': [],
        'chiller1_a_units': [],
        'chiller2_a_units': [],
        'cw1_a_units': [],
        'cw2_a_units': []
    }

    if time_period == 'day':
        # Daily data
        data = UtilityRunHoursUnit3Model.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')

        for entry in data:
            labels.append(entry.date.strftime('%Y-%m-%d'))
            graph_data['dg01_a'].append(float(entry.dg01_a or 0))
            graph_data['dg02_a'].append(float(entry.dg02_a or 0))
            graph_data['ac01_a'].append(float(entry.ac01_a or 0))
            graph_data['ac02_a'].append(float(entry.ac02_a or 0))
            graph_data['chiller1_a'].append(float(entry.chiller1_a or 0))
            graph_data['chiller2_a'].append(float(entry.chiller2_a or 0))
            graph_data['cw1_a'].append(float(entry.cw1_a or 0))
            graph_data['cw2_a'].append(float(entry.cw2_a or 0))
            graph_data['dg01_a_units'].append(float(entry.dg01_a_units or 0))
            graph_data['dg02_a_units'].append(float(entry.dg02_a_units or 0))
            graph_data['ac01_a_units'].append(float(entry.ac01_a_units or 0))
            graph_data['ac02_a_units'].append(float(entry.ac02_a_units or 0))
            graph_data['chiller1_a_units'].append(float(entry.chiller1_a_units or 0))
            graph_data['chiller2_a_units'].append(float(entry.chiller2_a_units or 0))
            graph_data['cw1_a_units'].append(float(entry.cw1_a_units or 0))
            graph_data['cw2_a_units'].append(float(entry.cw2_a_units or 0))

    elif time_period == 'month':
        # Monthly aggregation
        data = UtilityRunHoursUnit3Model.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'month': 'EXTRACT(MONTH FROM date)', 'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year', 'month').annotate(
            dg01_a=Sum('dg01_a'),
            dg02_a=Sum('dg02_a'),
            ac01_a=Sum('ac01_a'),
            ac02_a=Sum('ac02_a'),
            chiller1_a=Sum('chiller1_a'),
            chiller2_a=Sum('chiller2_a'),
            cw1_a=Sum('cw1_a'),
            cw2_a=Sum('cw2_a'),
            dg01_a_units=Sum('dg01_a_units'),
            dg02_a_units=Sum('dg02_a_units'),
            ac01_a_units=Sum('ac01_a_units'),
            ac02_a_units=Sum('ac02_a_units'),
            chiller1_a_units=Sum('chiller1_a_units'),
            chiller2_a_units=Sum('chiller2_a_units'),
            cw1_a_units=Sum('cw1_a_units'),
            cw2_a_units=Sum('cw2_a_units')
        ).order_by('year', 'month')

        for entry in data:
            labels.append(f"{int(entry['month'])}/{int(entry['year'])}")
            graph_data['dg01_a'].append(float(entry['dg01_a'] or 0))
            graph_data['dg02_a'].append(float(entry['dg02_a'] or 0))
            graph_data['ac01_a'].append(float(entry['ac01_a'] or 0))
            graph_data['ac02_a'].append(float(entry['ac02_a'] or 0))
            graph_data['chiller1_a'].append(float(entry['chiller1_a'] or 0))
            graph_data['chiller2_a'].append(float(entry['chiller2_a'] or 0))
            graph_data['cw1_a'].append(float(entry['cw1_a'] or 0))
            graph_data['cw2_a'].append(float(entry['cw2_a'] or 0))
            graph_data['dg01_a_units'].append(float(entry['dg01_a_units'] or 0))
            graph_data['dg02_a_units'].append(float(entry['dg02_a_units'] or 0))
            graph_data['ac01_a_units'].append(float(entry['ac01_a_units'] or 0))
            graph_data['ac02_a_units'].append(float(entry['ac02_a_units'] or 0))
            graph_data['chiller1_a_units'].append(float(entry['chiller1_a_units'] or 0))
            graph_data['chiller2_a_units'].append(float(entry['chiller2_a_units'] or 0))
            graph_data['cw1_a_units'].append(float(entry['cw1_a_units'] or 0))
            graph_data['cw2_a_units'].append(float(entry['cw2_a_units'] or 0))

    elif time_period in ['quarter-1', 'quarter-2', 'quarter-3', 'quarter-4']:
        # Quarterly view - individual quarters
        quarter_months = {
            'quarter-1': [4, 5, 6],      # Q1: Apr-Jun
            'quarter-2': [7, 8, 9],      # Q2: Jul-Sep
            'quarter-3': [10, 11, 12],   # Q3: Oct-Dec
            'quarter-4': [1, 2, 3]       # Q4: Jan-Mar
        }

        target_months = quarter_months[time_period]
        all_entries = UtilityRunHoursUnit3Model.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')

        # Filter entries by target quarter months
        quarters_by_year = {}
        for entry in all_entries:
            if entry.date.month in target_months:
                year = entry.date.year
                if year not in quarters_by_year:
                    quarters_by_year[year] = {
                        'dg01_a': [],
                        'dg02_a': [],
                        'ac01_a': [],
                        'ac02_a': [],
                        'chiller1_a': [],
                        'chiller2_a': [],
                        'cw1_a': [],
                        'cw2_a': [],
                        'dg01_a_units': [],
                        'dg02_a_units': [],
                        'ac01_a_units': [],
                        'ac02_a_units': [],
                        'chiller1_a_units': [],
                        'chiller2_a_units': [],
                        'cw1_a_units': [],
                        'cw2_a_units': []
                    }

                quarters_by_year[year]['dg01_a'].append(float(entry.dg01_a or 0))
                quarters_by_year[year]['dg02_a'].append(float(entry.dg02_a or 0))
                quarters_by_year[year]['ac01_a'].append(float(entry.ac01_a or 0))
                quarters_by_year[year]['ac02_a'].append(float(entry.ac02_a or 0))
                quarters_by_year[year]['chiller1_a'].append(float(entry.chiller1_a or 0))
                quarters_by_year[year]['chiller2_a'].append(float(entry.chiller2_a or 0))
                quarters_by_year[year]['cw1_a'].append(float(entry.cw1_a or 0))
                quarters_by_year[year]['cw2_a'].append(float(entry.cw2_a or 0))
                quarters_by_year[year]['dg01_a_units'].append(float(entry.dg01_a_units or 0))
                quarters_by_year[year]['dg02_a_units'].append(float(entry.dg02_a_units or 0))
                quarters_by_year[year]['ac01_a_units'].append(float(entry.ac01_a_units or 0))
                quarters_by_year[year]['ac02_a_units'].append(float(entry.ac02_a_units or 0))
                quarters_by_year[year]['chiller1_a_units'].append(float(entry.chiller1_a_units or 0))
                quarters_by_year[year]['chiller2_a_units'].append(float(entry.chiller2_a_units or 0))
                quarters_by_year[year]['cw1_a_units'].append(float(entry.cw1_a_units or 0))
                quarters_by_year[year]['cw2_a_units'].append(float(entry.cw2_a_units or 0))

        # Aggregate by year
        for year in sorted(quarters_by_year.keys()):
            labels.append(f"{time_period.replace('quarter-', 'Q')} {year}")
            graph_data['dg01_a'].append(float(sum(quarters_by_year[year]['dg01_a'])))
            graph_data['dg02_a'].append(float(sum(quarters_by_year[year]['dg02_a'])))
            graph_data['ac01_a'].append(float(sum(quarters_by_year[year]['ac01_a'])))
            graph_data['ac02_a'].append(float(sum(quarters_by_year[year]['ac02_a'])))
            graph_data['chiller1_a'].append(float(sum(quarters_by_year[year]['chiller1_a'])))
            graph_data['chiller2_a'].append(float(sum(quarters_by_year[year]['chiller2_a'])))
            graph_data['cw1_a'].append(float(sum(quarters_by_year[year]['cw1_a'])))
            graph_data['cw2_a'].append(float(sum(quarters_by_year[year]['cw2_a'])))
            graph_data['dg01_a_units'].append(float(sum(quarters_by_year[year]['dg01_a_units'])))
            graph_data['dg02_a_units'].append(float(sum(quarters_by_year[year]['dg02_a_units'])))
            graph_data['ac01_a_units'].append(float(sum(quarters_by_year[year]['ac01_a_units'])))
            graph_data['ac02_a_units'].append(float(sum(quarters_by_year[year]['ac02_a_units'])))
            graph_data['chiller1_a_units'].append(float(sum(quarters_by_year[year]['chiller1_a_units'])))
            graph_data['chiller2_a_units'].append(float(sum(quarters_by_year[year]['chiller2_a_units'])))
            graph_data['cw1_a_units'].append(float(sum(quarters_by_year[year]['cw1_a_units'])))
            graph_data['cw2_a_units'].append(float(sum(quarters_by_year[year]['cw2_a_units'])))

    elif time_period == 'year':
        # Yearly aggregation
        data = UtilityRunHoursUnit3Model.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year').annotate(
            dg01_a=Sum('dg01_a'),
            dg02_a=Sum('dg02_a'),
            ac01_a=Sum('ac01_a'),
            ac02_a=Sum('ac02_a'),
            chiller1_a=Sum('chiller1_a'),
            chiller2_a=Sum('chiller2_a'),
            cw1_a=Sum('cw1_a'),
            cw2_a=Sum('cw2_a'),
            dg01_a_units=Sum('dg01_a_units'),
            dg02_a_units=Sum('dg02_a_units'),
            ac01_a_units=Sum('ac01_a_units'),
            ac02_a_units=Sum('ac02_a_units'),
            chiller1_a_units=Sum('chiller1_a_units'),
            chiller2_a_units=Sum('chiller2_a_units'),
            cw1_a_units=Sum('cw1_a_units'),
            cw2_a_units=Sum('cw2_a_units')
        ).order_by('year')

        for entry in data:
            labels.append(str(int(entry['year'])))
            graph_data['dg01_a'].append(float(entry['dg01_a'] or 0))
            graph_data['dg02_a'].append(float(entry['dg02_a'] or 0))
            graph_data['ac01_a'].append(float(entry['ac01_a'] or 0))
            graph_data['ac02_a'].append(float(entry['ac02_a'] or 0))
            graph_data['chiller1_a'].append(float(entry['chiller1_a'] or 0))
            graph_data['chiller2_a'].append(float(entry['chiller2_a'] or 0))
            graph_data['cw1_a'].append(float(entry['cw1_a'] or 0))
            graph_data['cw2_a'].append(float(entry['cw2_a'] or 0))
            graph_data['dg01_a_units'].append(float(entry['dg01_a_units'] or 0))
            graph_data['dg02_a_units'].append(float(entry['dg02_a_units'] or 0))
            graph_data['ac01_a_units'].append(float(entry['ac01_a_units'] or 0))
            graph_data['ac02_a_units'].append(float(entry['ac02_a_units'] or 0))
            graph_data['chiller1_a_units'].append(float(entry['chiller1_a_units'] or 0))
            graph_data['chiller2_a_units'].append(float(entry['chiller2_a_units'] or 0))
            graph_data['cw1_a_units'].append(float(entry['cw1_a_units'] or 0))
            graph_data['cw2_a_units'].append(float(entry['cw2_a_units'] or 0))

    # Get current selected graph data
    current_graph_data = graph_data.get(selected_graph, [])

    # Graph configurations
    graph_configs = {
        'dg01_a': {
            'title': 'DG-01',
            'label': 'DG-01 Reading (hours)',
            'color': '#FF6384'
        },
        'dg02_a': {
            'title': 'DG-02',
            'label': 'DG-02 Reading (hours)',
            'color': '#36A2EB'
        },
        'ac01_a': {
            'title': 'Air Compressor-01',
            'label': 'Air Compressor-01 Reading (hours)',
            'color': '#FFCE56'
        },
        'ac02_a': {
            'title': 'Air Compressor-02',
            'label': 'Air Compressor-02 Reading (hours)',
            'color': '#4BC0C0'
        },
        'chiller1_a': {
            'title': 'Chiller Compressor-1',
            'label': 'Chiller Compressor-1 Reading (hours)',
            'color': '#9966FF'
        },
        'chiller2_a': {
            'title': 'Chiller Compressor-2',
            'label': 'Chiller Compressor-2 Reading (hours)',
            'color': '#FF9F40'
        },
        'cw1_a': {
            'title': 'CW Pump-1',
            'label': 'CW Pump-1 Reading (hours)',
            'color': '#C9CBCF'
        },
        'cw2_a': {
            'title': 'CW Pump-2',
            'label': 'CW Pump-2 Reading (hours)',
            'color': '#4ECDC4'
        },
        'dg01_a_units': {
            'title': 'DG-01 Units',
            'label': 'DG-01 Units (hours/day)',
            'color': '#45B7D1'
        },
        'dg02_a_units': {
            'title': 'DG-02 Units',
            'label': 'DG-02 Units (hours/day)',
            'color': '#96CEB4'
        },
        'ac01_a_units': {
            'title': 'AC-01 Units',
            'label': 'AC-01 Units (hours/day)',
            'color': '#FECA57'
        },
        'ac02_a_units': {
            'title': 'AC-02 Units',
            'label': 'AC-02 Units (hours/day)',
            'color': '#FF9FF3'
        },
        'chiller1_a_units': {
            'title': 'Chiller1 Units',
            'label': 'Chiller1 Units (hours/day)',
            'color': '#54A0FF'
        },
        'chiller2_a_units': {
            'title': 'Chiller2 Units',
            'label': 'Chiller2 Units (hours/day)',
            'color': '#5F27CD'
        },
        'cw1_a_units': {
            'title': 'CW1 Units',
            'label': 'CW1 Units (hours/day)',
            'color': '#00D2D3'
        },
        'cw2_a_units': {
            'title': 'CW2 Units',
            'label': 'CW2 Units (hours/day)',
            'color': '#FF9F43'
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

    return render(request, 'unit3/utility_run_hours_graphs_unit3.html', context)


def _get_available_entries(request):
    """Fetch available entries for comparison based on type"""
    comparison_type = request.POST.get('comparison_type')
    entries = []

    if comparison_type == 'day':
        # Get all unique dates from database
        dates = UtilityRunHoursUnit3Model.objects.values_list('date', flat=True).distinct().order_by('-date')
        entries = [{'value': str(d), 'label': d.strftime('%A, %B %d, %Y')} for d in dates]

    elif comparison_type == 'week':
        # Get weeks (ISO week numbers with year)
        from datetime import datetime
        all_entries = UtilityRunHoursUnit3Model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = UtilityRunHoursUnit3Model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = UtilityRunHoursUnit3Model.objects.all().order_by('-date').values_list('date', flat=True)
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
        years = UtilityRunHoursUnit3Model.objects.extra(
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
            'dg01_a': 'DG-01',
            'dg02_a': 'DG-02',
            'ac01_a': 'Air Compressor-01',
            'ac02_a': 'Air Compressor-02',
            'chiller1_a': 'Chiller Compressor-1',
            'chiller2_a': 'Chiller Compressor-2',
            'cw1_a': 'CW Pump-1',
            'cw2_a': 'CW Pump-2',
            'dg01_a_units': 'DG-01 Units',
            'dg02_a_units': 'DG-02 Units',
            'ac01_a_units': 'AC-01 Units',
            'ac02_a_units': 'AC-02 Units',
            'chiller1_a_units': 'Chiller1 Units',
            'chiller2_a_units': 'Chiller2 Units',
            'cw1_a_units': 'CW1 Units',
            'cw2_a_units': 'CW2 Units'
        }

        for entry_idx, entry in enumerate(comparison_entries):
            print(f"\n>>> PROCESSING ENTRY {entry_idx} <<<")
            entry_type = entry['type']
            entry_value = str(entry['value'])  # Ensure value is a string
            label = entry['label']
            graph_type = entry.get('graph', 'dg01_a')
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

                day_data = UtilityRunHoursUnit3Model.objects.filter(date=day_date).first()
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

                week_entries = UtilityRunHoursUnit3Model.objects.filter(
                    date__range=[week_start, week_end]
                )
                print(f"    Found {week_entries.count()} entries for this week")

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

                month_entries = UtilityRunHoursUnit3Model.objects.filter(
                    date__range=[month_start, month_end]
                )
                print(f"    Found {month_entries.count()} entries for this month")

                aggregate = month_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                data_value = float(aggregate['value'] or 0)
                print(f"    Using SUM aggregation")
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
                quarter_data = UtilityRunHoursUnit3Model.objects.filter(
                    date__year=year if quarter in [1, 2, 3] else year,
                    date__month__in=target_months
                )
                print(f"    Target months: {target_months}, found {quarter_data.count()} entries")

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

                year_data = UtilityRunHoursUnit3Model.objects.filter(date__year=year)
                print(f"    Found {year_data.count()} entries for this year")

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
        'dg01_a': 'dg01_a',
        'dg02_a': 'dg02_a',
        'ac01_a': 'ac01_a',
        'ac02_a': 'ac02_a',
        'chiller1_a': 'chiller1_a',
        'chiller2_a': 'chiller2_a',
        'cw1_a': 'cw1_a',
        'cw2_a': 'cw2_a',
        'dg01_a_units': 'dg01_a_units',
        'dg02_a_units': 'dg02_a_units',
        'ac01_a_units': 'ac01_a_units',
        'ac02_a_units': 'ac02_a_units',
        'chiller1_a_units': 'chiller1_a_units',
        'chiller2_a_units': 'chiller2_a_units',
        'cw1_a_units': 'cw1_a_units',
        'cw2_a_units': 'cw2_a_units'
    }

    actual_field = field_mapping.get(field_name, field_name)
    return float(getattr(obj, actual_field, 0) or 0)


def _get_aggregated_field(field_name):
    """Get the appropriate aggregation function for a field"""
    field_mapping = {
        'dg01_a': 'dg01_a',
        'dg02_a': 'dg02_a',
        'ac01_a': 'ac01_a',
        'ac02_a': 'ac02_a',
        'chiller1_a': 'chiller1_a',
        'chiller2_a': 'chiller2_a',
        'cw1_a': 'cw1_a',
        'cw2_a': 'cw2_a',
        'dg01_a_units': 'dg01_a_units',
        'dg02_a_units': 'dg02_a_units',
        'ac01_a_units': 'ac01_a_units',
        'ac02_a_units': 'ac02_a_units',
        'chiller1_a_units': 'chiller1_a_units',
        'chiller2_a_units': 'chiller2_a_units',
        'cw1_a_units': 'cw1_a_units',
        'cw2_a_units': 'cw2_a_units'
    }

    actual_field = field_mapping.get(field_name, field_name)
    return Sum(actual_field)


# Field mapping for aggregations
field_mapping = {
    'dg01_a': 'dg01_a',
    'dg02_a': 'dg02_a',
    'ac01_a': 'ac01_a',
    'ac02_a': 'ac02_a',
    'chiller1_a': 'chiller1_a',
    'chiller2_a': 'chiller2_a',
    'cw1_a': 'cw1_a',
    'cw2_a': 'cw2_a',
    'dg01_a_units': 'dg01_a_units',
    'dg02_a_units': 'dg02_a_units',
    'ac01_a_units': 'ac01_a_units',
    'ac02_a_units': 'ac02_a_units',
    'chiller1_a_units': 'chiller1_a_units',
    'chiller2_a_units': 'chiller2_a_units',
    'cw1_a_units': 'cw1_a_units',
    'cw2_a_units': 'cw2_a_units'
}