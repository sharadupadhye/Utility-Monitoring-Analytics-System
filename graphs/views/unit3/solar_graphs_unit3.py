from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.db.models import Sum, Avg, Count, F
from datetime import datetime, timedelta, date
from unit3_forms.models.models_unit3 import Solar_unit3_model
import json
from decimal import Decimal


@require_http_methods(["GET", "POST"])
def solar_graphs_unit3(request):
    """
    View for displaying Solar unit-3 graphs with filters
    Graphs include:
    - Generation Status
    - Solar Electricity Generated (kWh)
    - Solar Specific Yield
    - Expected Solar Generation (kWh)
    - Solar Generation Yield (%)
    - CO2 Emissions prevented due to solar setup (tCO2/MWh)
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
    selected_graph = request.GET.get('graph', 'solar_electricity_generated_kwh') or request.POST.get('graph', 'solar_electricity_generated_kwh')
    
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
    data = Solar_unit3_model.objects.filter(
        date__range=[start_date, end_date]
    ).values('date').order_by('date')
    
    # Process data based on time period
    labels = []
    graph_data = {
        'generation_status': [],
        'solar_electricity_generated_kwh': [],
        'solar_specific_yield': [],
        'expected_solar_generation_kwh': [],
        'solar_generation_yield_pct': [],
        'co2_emissions_prevented_tco2_mwh': []
    }
    
    if time_period == 'day':
        # Daily data
        data = Solar_unit3_model.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')
        
        for entry in data:
            labels.append(entry.date.strftime('%Y-%m-%d'))
            graph_data['generation_status'].append(str(entry.generation_status or 'N/A'))
            graph_data['solar_electricity_generated_kwh'].append(float(entry.solar_electricity_generated_kwh or 0))
            graph_data['solar_specific_yield'].append(float(entry.solar_specific_yield or 0))
            graph_data['expected_solar_generation_kwh'].append(float(entry.expected_solar_generation_kwh or 0))
            graph_data['solar_generation_yield_pct'].append(float(entry.solar_generation_yield_pct or 0))
            graph_data['co2_emissions_prevented_tco2_mwh'].append(float(entry.co2_emissions_prevented_tco2_mwh or 0))
    
    elif time_period == 'month':
        # Monthly aggregation
        data = Solar_unit3_model.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'month': 'EXTRACT(MONTH FROM date)', 'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year', 'month').annotate(
            solar_electricity_generated_kwh=Sum('solar_electricity_generated_kwh'),
            solar_specific_yield=Avg('solar_specific_yield'),
            expected_solar_generation_kwh=Sum('expected_solar_generation_kwh'),
            solar_generation_yield_pct=Avg('solar_generation_yield_pct'),
            co2_emissions_prevented_tco2_mwh=Avg('co2_emissions_prevented_tco2_mwh')
        ).order_by('year', 'month')
        
        for entry in data:
            labels.append(f"{int(entry['month'])}/{int(entry['year'])}")
            graph_data['generation_status'].append('Monthly Aggregate')
            graph_data['solar_electricity_generated_kwh'].append(float(entry['solar_electricity_generated_kwh'] or 0))
            graph_data['solar_specific_yield'].append(float(entry['solar_specific_yield'] or 0))
            graph_data['expected_solar_generation_kwh'].append(float(entry['expected_solar_generation_kwh'] or 0))
            graph_data['solar_generation_yield_pct'].append(float(entry['solar_generation_yield_pct'] or 0))
            graph_data['co2_emissions_prevented_tco2_mwh'].append(float(entry['co2_emissions_prevented_tco2_mwh'] or 0))
    
    elif time_period in ['quarter-1', 'quarter-2', 'quarter-3', 'quarter-4']:
        # Quarterly view - individual quarters
        quarter_months = {
            'quarter-1': [4, 5, 6],      # Q1: Apr-Jun
            'quarter-2': [7, 8, 9],      # Q2: Jul-Sep
            'quarter-3': [10, 11, 12],   # Q3: Oct-Dec
            'quarter-4': [1, 2, 3]       # Q4: Jan-Mar
        }
        
        target_months = quarter_months[time_period]
        all_entries = Solar_unit3_model.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')
        
        # Filter entries by target quarter months
        quarters_by_year = {}
        for entry in all_entries:
            if entry.date.month in target_months:
                year = entry.date.year
                if year not in quarters_by_year:
                    quarters_by_year[year] = {
                        'solar_electricity_generated_kwh': [],
                        'solar_specific_yield': [],
                        'expected_solar_generation_kwh': [],
                        'solar_generation_yield_pct': [],
                        'co2_emissions_prevented_tco2_mwh': []
                    }
                
                quarters_by_year[year]['solar_electricity_generated_kwh'].append(float(entry.solar_electricity_generated_kwh or 0))
                quarters_by_year[year]['solar_specific_yield'].append(float(entry.solar_specific_yield or 0))
                quarters_by_year[year]['expected_solar_generation_kwh'].append(float(entry.expected_solar_generation_kwh or 0))
                quarters_by_year[year]['solar_generation_yield_pct'].append(float(entry.solar_generation_yield_pct or 0))
                quarters_by_year[year]['co2_emissions_prevented_tco2_mwh'].append(float(entry.co2_emissions_prevented_tco2_mwh or 0))
        
        # Aggregate by year
        for year in sorted(quarters_by_year.keys()):
            labels.append(f"{time_period.replace('quarter-', 'Q')} {year}")
            graph_data['generation_status'].append(f"{time_period.replace('quarter-', 'Q')} {year}")
            graph_data['solar_electricity_generated_kwh'].append(float(sum(quarters_by_year[year]['solar_electricity_generated_kwh'])))
            avg_yield = sum(quarters_by_year[year]['solar_specific_yield']) / len(quarters_by_year[year]['solar_specific_yield']) if quarters_by_year[year]['solar_specific_yield'] else 0
            graph_data['solar_specific_yield'].append(float(avg_yield))
            graph_data['expected_solar_generation_kwh'].append(float(sum(quarters_by_year[year]['expected_solar_generation_kwh'])))
            avg_pct = sum(quarters_by_year[year]['solar_generation_yield_pct']) / len(quarters_by_year[year]['solar_generation_yield_pct']) if quarters_by_year[year]['solar_generation_yield_pct'] else 0
            graph_data['solar_generation_yield_pct'].append(float(avg_pct))
            avg_co2 = sum(quarters_by_year[year]['co2_emissions_prevented_tco2_mwh']) / len(quarters_by_year[year]['co2_emissions_prevented_tco2_mwh']) if quarters_by_year[year]['co2_emissions_prevented_tco2_mwh'] else 0
            graph_data['co2_emissions_prevented_tco2_mwh'].append(float(avg_co2))
    
    elif time_period == 'year':
        # Yearly aggregation
        data = Solar_unit3_model.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year').annotate(
            solar_electricity_generated_kwh=Sum('solar_electricity_generated_kwh'),
            solar_specific_yield=Avg('solar_specific_yield'),
            expected_solar_generation_kwh=Sum('expected_solar_generation_kwh'),
            solar_generation_yield_pct=Avg('solar_generation_yield_pct'),
            co2_emissions_prevented_tco2_mwh=Avg('co2_emissions_prevented_tco2_mwh')
        ).order_by('year')
        
        for entry in data:
            labels.append(str(int(entry['year'])))
            graph_data['generation_status'].append(f"Year {int(entry['year'])}")
            graph_data['solar_electricity_generated_kwh'].append(float(entry['solar_electricity_generated_kwh'] or 0))
            graph_data['solar_specific_yield'].append(float(entry['solar_specific_yield'] or 0))
            graph_data['expected_solar_generation_kwh'].append(float(entry['expected_solar_generation_kwh'] or 0))
            graph_data['solar_generation_yield_pct'].append(float(entry['solar_generation_yield_pct'] or 0))
            graph_data['co2_emissions_prevented_tco2_mwh'].append(float(entry['co2_emissions_prevented_tco2_mwh'] or 0))
    
    # Get current selected graph data
    current_graph_data = graph_data.get(selected_graph, [])
    
    # Graph configurations
    graph_configs = {
        'solar_electricity_generated_kwh': {
            'title': 'Solar Electricity Generated',
            'label': 'kWh',
            'color': '#FFC107'
        },
        'solar_specific_yield': {
            'title': 'Solar Specific Yield',
            'label': 'kWh/kWp',
            'color': '#FF9800'
        },
        'expected_solar_generation_kwh': {
            'title': 'Expected Solar Generation',
            'label': 'kWh',
            'color': '#FF6F00'
        },
        'solar_generation_yield_pct': {
            'title': 'Solar Generation Yield (%)',
            'label': 'Percentage',
            'color': '#F57C00'
        },
        'co2_emissions_prevented_tco2_mwh': {
            'title': 'CO2 Emissions Prevented',
            'label': 'tCO₂/MWh',
            'color': '#00BCD4'
        },
        'generation_status': {
            'title': 'Generation Status',
            'label': 'Status',
            'color': '#4CAF50'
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
    
    return render(request, 'unit3/solar_graphs_unit3.html', context)


def _get_available_entries(request):
    """Fetch available entries for comparison based on type"""
    comparison_type = request.POST.get('comparison_type')
    entries = []
    
    if comparison_type == 'day':
        # Get all unique dates from database
        dates = Solar_unit3_model.objects.values_list('date', flat=True).distinct().order_by('-date')
        entries = [{'value': str(d), 'label': d.strftime('%A, %B %d, %Y')} for d in dates]
        
    elif comparison_type == 'week':
        # Get weeks (ISO week numbers with year)
        from datetime import datetime
        all_entries = Solar_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = Solar_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = Solar_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        years = Solar_unit3_model.objects.extra(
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
        
        # Graph label mapping
        graph_labels = {
            'solar_electricity_generated_kwh': 'Solar Electricity Generated (kWh)',
            'solar_specific_yield': 'Solar Specific Yield (kWh/kWp)',
            'expected_solar_generation_kwh': 'Expected Solar Generation (kWh)',
            'solar_generation_yield_pct': 'Solar Generation Yield (%)',
            'co2_emissions_prevented_tco2_mwh': 'CO2 Emissions Prevented (tCO₂/MWh)',
            'generation_status': 'Generation Status'
        }
        
        for entry_idx, entry in enumerate(comparison_entries):
            entry_type = entry['type']
            entry_value = str(entry['value'])  # Ensure value is a string
            label = entry['label']
            graph_type = entry.get('graph', 'solar_electricity_generated_kwh')
            graph_label = entry.get('graphLabel', graph_labels.get(graph_type, 'Unknown'))
            
            data_value = 0
            
            if entry_type == 'day':
                try:
                    day_date = datetime.strptime(entry_value, '%Y-%m-%d').date()
                except (ValueError, AttributeError) as e:
                    continue
                    
                day_data = Solar_unit3_model.objects.filter(date=day_date).first()
                if day_data:
                    data_value = float(_get_field_value(day_data, graph_type))
                    
            elif entry_type == 'week':
                try:
                    iso_year, iso_week = map(int, entry_value.split('-W'))
                except (ValueError, AttributeError) as e:
                    continue
                    
                week_start = datetime.strptime(f"{iso_year}-W{iso_week:02d}-1", "%Y-W%W-%w").date()
                week_end = week_start + timedelta(days=6)
                
                week_entries = Solar_unit3_model.objects.filter(
                    date__range=[week_start, week_end]
                )

                if graph_type in ['solar_specific_yield', 'solar_generation_yield_pct', 'co2_emissions_prevented_tco2_mwh']:
                    aggregate = week_entries.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                else:
                    aggregate = week_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                    
            elif entry_type == 'month':
                try:
                    if len(entry_value) == 7 and entry_value[4] == '-':
                        month_date = datetime.strptime(entry_value, '%Y-%m')
                    else:
                        month_date = datetime.strptime(entry_value, '%Y').replace(month=1)
                except ValueError as e:
                    continue
                    
                month_start = month_date.replace(day=1)
                if month_date.month == 12:
                    month_end = month_date.replace(year=month_date.year + 1, month=1, day=1) - timedelta(days=1)
                else:
                    month_end = month_date.replace(month=month_date.month + 1, day=1) - timedelta(days=1)
                
                month_entries = Solar_unit3_model.objects.filter(
                    date__range=[month_start, month_end]
                )
                
                if graph_type in ['solar_specific_yield', 'solar_generation_yield_pct', 'co2_emissions_prevented_tco2_mwh']:
                    aggregate = month_entries.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                else:
                    aggregate = month_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                    
            elif entry_type == 'quarter':
                try:
                    year, quarter = entry_value.split('-Q')
                    year = int(year)
                    quarter = int(quarter)
                except (ValueError, AttributeError) as e:
                    continue
                
                quarter_months = {
                    1: [4, 5, 6],
                    2: [7, 8, 9],
                    3: [10, 11, 12],
                    4: [1, 2, 3]
                }
                
                target_months = quarter_months[quarter]
                quarter_data = Solar_unit3_model.objects.filter(
                    date__year=year if quarter in [1, 2, 3] else year,
                    date__month__in=target_months
                )
                
                if graph_type in ['solar_specific_yield', 'solar_generation_yield_pct', 'co2_emissions_prevented_tco2_mwh']:
                    aggregate = quarter_data.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                else:
                    aggregate = quarter_data.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                    
            elif entry_type == 'year':
                try:
                    year = int(entry_value)
                except (ValueError, TypeError) as e:
                    continue
                    
                year_data = Solar_unit3_model.objects.filter(date__year=year)
                
                if graph_type in ['solar_specific_yield', 'solar_generation_yield_pct', 'co2_emissions_prevented_tco2_mwh']:
                    aggregate = year_data.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
                else:
                    aggregate = year_data.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                    data_value = float(aggregate['value'] or 0)
            else:
                continue
            
            if data_value >= 0 or data_value == 0:
                item = {
                    'label': label,
                    'value': data_value,
                    'graphLabel': graph_label,
                    'graph': graph_type,
                    'periodType': entry_type
                }
                comparison_data.append(item)
        
        return JsonResponse({
            'success': True,
            'comparison_data': comparison_data
        })
    except Exception as e:
        import traceback
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


def _get_field_value(obj, field_name):
    """Get the value of a field from a model object"""
    field_mapping = {
        'solar_electricity_generated_kwh': 'solar_electricity_generated_kwh',
        'solar_specific_yield': 'solar_specific_yield',
        'expected_solar_generation_kwh': 'expected_solar_generation_kwh',
        'solar_generation_yield_pct': 'solar_generation_yield_pct',
        'co2_emissions_prevented_tco2_mwh': 'co2_emissions_prevented_tco2_mwh',
        'generation_status': 'generation_status'
    }
    
    actual_field = field_mapping.get(field_name, field_name)
    value = getattr(obj, actual_field, 0)
    if field_name == 'generation_status':
        return str(value or 'N/A')
    return float(value or 0)


def _get_aggregated_field(field_name):
    """Get the appropriate aggregation function for a field"""
    field_mapping = {
        'solar_electricity_generated_kwh': 'solar_electricity_generated_kwh',
        'solar_specific_yield': 'solar_specific_yield',
        'expected_solar_generation_kwh': 'expected_solar_generation_kwh',
        'solar_generation_yield_pct': 'solar_generation_yield_pct',
        'co2_emissions_prevented_tco2_mwh': 'co2_emissions_prevented_tco2_mwh',
        'generation_status': 'generation_status'
    }
    
    actual_field = field_mapping.get(field_name, field_name)
    if field_name in ['solar_specific_yield', 'solar_generation_yield_pct', 'co2_emissions_prevented_tco2_mwh']:
        return Avg(actual_field)
    else:
        return Sum(actual_field)


# Field mapping for aggregations
field_mapping = {
    'solar_electricity_generated_kwh': 'solar_electricity_generated_kwh',
    'solar_specific_yield': 'solar_specific_yield',
    'expected_solar_generation_kwh': 'expected_solar_generation_kwh',
    'solar_generation_yield_pct': 'solar_generation_yield_pct',
    'co2_emissions_prevented_tco2_mwh': 'co2_emissions_prevented_tco2_mwh',
    'generation_status': 'generation_status'
}
