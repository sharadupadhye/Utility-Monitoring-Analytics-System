from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.db.models import Sum, Avg
from datetime import datetime, timedelta
from unit3_forms.models.models_unit3 import EnergyFuel_unit3_model
import json


@require_http_methods(["GET", "POST"])
def energy_fuel_graphs_unit3(request):
    """View for displaying Energy Fuel Unit-3 graphs with filters."""
    action = request.GET.get('action') or request.POST.get('action')

    if action == 'get_available_entries':
        return _get_available_entries(request)
    elif action == 'get_comparison_data':
        return _get_comparison_data(request)

    start_date = request.GET.get('start_date') or request.POST.get('start_date')
    end_date = request.GET.get('end_date') or request.POST.get('end_date')
    time_period = request.GET.get('time_period', 'day') or request.POST.get('time_period', 'day')
    selected_graph = request.GET.get('graph', 'electricity_drawn_from_grid') or request.POST.get('graph', 'electricity_drawn_from_grid')

    if not end_date:
        end_date = datetime.now().date()
    else:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()

    if not start_date:
        start_date = end_date - timedelta(days=30)
    else:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()

    graph_data = {
        'electricity_drawn_from_grid': [],
        'electricity_generated_by_diesel_generators': [],
        'total_electricity_grid_dg': [],
        'electricity_generated_by_solar_plant': [],
        'total_electricity_grid_dg_solar': [],
        'cost_of_diesel_per_ltr': [],
        'per_kwh_cost_cumulative_grid_mseb': [],
        'total_cost_grid_mseb': [],
        'dg_fuel_efficiency': [],
        'cost_per_kwh_dg': [],
        'cost_per_kwh_solar': [],
        'cost_savings_from_solar': []
    }
    labels = []

    if time_period == 'day':
        entries = EnergyFuel_unit3_model.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')

        for entry in entries:
            labels.append(entry.date.strftime('%Y-%m-%d'))
            graph_data['electricity_drawn_from_grid'].append(float(entry.grid_electricity_kwh or 0))
            graph_data['electricity_generated_by_diesel_generators'].append(float(entry.dg_generated_kwh or 0))
            graph_data['total_electricity_grid_dg'].append(float(entry.total_grid_plus_dg_kwh or 0))
            graph_data['electricity_generated_by_solar_plant'].append(float(entry.solar_generated_kwh or 0))
            graph_data['total_electricity_grid_dg_solar'].append(float(entry.total_grid_dg_solar_kwh or 0))
            graph_data['cost_of_diesel_per_ltr'].append(float(entry.diesel_cost_per_ltr or 0))
            graph_data['per_kwh_cost_cumulative_grid_mseb'].append(float(entry.grid_per_kwh_cost_cumulative or 0))
            graph_data['total_cost_grid_mseb'].append(float(entry.total_cost_grid_mseb or 0))
            graph_data['dg_fuel_efficiency'].append(float(entry.dg_fuel_efficiency_kwh_per_ltr or 0))
            graph_data['cost_per_kwh_dg'].append(float(entry.cost_per_kwh_dg or 0))
            graph_data['cost_per_kwh_solar'].append(float(entry.cost_per_kwh_solar or 0))
            graph_data['cost_savings_from_solar'].append(float(entry.cost_savings_from_solar or 0))

    elif time_period == 'month':
        entries = EnergyFuel_unit3_model.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'month': 'EXTRACT(MONTH FROM date)', 'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year', 'month').annotate(
            electricity_drawn_from_grid=Sum('grid_electricity_kwh'),
            electricity_generated_by_diesel_generators=Sum('dg_generated_kwh'),
            total_electricity_grid_dg=Sum('total_grid_plus_dg_kwh'),
            electricity_generated_by_solar_plant=Sum('solar_generated_kwh'),
            total_electricity_grid_dg_solar=Sum('total_grid_dg_solar_kwh'),
            cost_of_diesel_per_ltr=Avg('diesel_cost_per_ltr'),
            per_kwh_cost_cumulative_grid_mseb=Avg('grid_per_kwh_cost_cumulative'),
            total_cost_grid_mseb=Sum('total_cost_grid_mseb'),
            dg_fuel_efficiency=Avg('dg_fuel_efficiency_kwh_per_ltr'),
            cost_per_kwh_dg=Avg('cost_per_kwh_dg'),
            cost_per_kwh_solar=Avg('cost_per_kwh_solar'),
            cost_savings_from_solar=Sum('cost_savings_from_solar')
        ).order_by('year', 'month')

        for entry in entries:
            labels.append(f"{int(entry['month'])}/{int(entry['year'])}")
            for key in graph_data:
                graph_data[key].append(float(entry.get(key) or 0))

    elif time_period in ['quarter-1', 'quarter-2', 'quarter-3', 'quarter-4']:
        quarter_months = {
            'quarter-1': [4, 5, 6],
            'quarter-2': [7, 8, 9],
            'quarter-3': [10, 11, 12],
            'quarter-4': [1, 2, 3]
        }
        target_months = quarter_months[time_period]
        all_entries = EnergyFuel_unit3_model.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')

        quarters_by_year = {}
        for entry in all_entries:
            if entry.date.month in target_months:
                year = entry.date.year
                if year not in quarters_by_year:
                    quarters_by_year[year] = {key: [] for key in graph_data}
                quarters_by_year[year]['electricity_drawn_from_grid'].append(float(entry.grid_electricity_kwh or 0))
                quarters_by_year[year]['electricity_generated_by_diesel_generators'].append(float(entry.dg_generated_kwh or 0))
                quarters_by_year[year]['total_electricity_grid_dg'].append(float(entry.total_grid_plus_dg_kwh or 0))
                quarters_by_year[year]['electricity_generated_by_solar_plant'].append(float(entry.solar_generated_kwh or 0))
                quarters_by_year[year]['total_electricity_grid_dg_solar'].append(float(entry.total_grid_dg_solar_kwh or 0))
                quarters_by_year[year]['cost_of_diesel_per_ltr'].append(float(entry.diesel_cost_per_ltr or 0))
                quarters_by_year[year]['per_kwh_cost_cumulative_grid_mseb'].append(float(entry.grid_per_kwh_cost_cumulative or 0))
                quarters_by_year[year]['total_cost_grid_mseb'].append(float(entry.total_cost_grid_mseb or 0))
                quarters_by_year[year]['dg_fuel_efficiency'].append(float(entry.dg_fuel_efficiency_kwh_per_ltr or 0))
                quarters_by_year[year]['cost_per_kwh_dg'].append(float(entry.cost_per_kwh_dg or 0))
                quarters_by_year[year]['cost_per_kwh_solar'].append(float(entry.cost_per_kwh_solar or 0))
                quarters_by_year[year]['cost_savings_from_solar'].append(float(entry.cost_savings_from_solar or 0))

        for year in sorted(quarters_by_year.keys()):
            labels.append(f"Q{int(time_period.split('-')[1])} {year}")
            for key in graph_data:
                values = quarters_by_year[year][key]
                if key in ['cost_of_diesel_per_ltr', 'per_kwh_cost_cumulative_grid_mseb', 'dg_fuel_efficiency', 'cost_per_kwh_dg', 'cost_per_kwh_solar']:
                    graph_data[key].append(float(sum(values) / len(values) if values else 0))
                else:
                    graph_data[key].append(float(sum(values) if values else 0))

    elif time_period == 'year':
        entries = EnergyFuel_unit3_model.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year').annotate(
            electricity_drawn_from_grid=Sum('grid_electricity_kwh'),
            electricity_generated_by_diesel_generators=Sum('dg_generated_kwh'),
            total_electricity_grid_dg=Sum('total_grid_plus_dg_kwh'),
            electricity_generated_by_solar_plant=Sum('solar_generated_kwh'),
            total_electricity_grid_dg_solar=Sum('total_grid_dg_solar_kwh'),
            cost_of_diesel_per_ltr=Avg('diesel_cost_per_ltr'),
            per_kwh_cost_cumulative_grid_mseb=Avg('grid_per_kwh_cost_cumulative'),
            total_cost_grid_mseb=Sum('total_cost_grid_mseb'),
            dg_fuel_efficiency=Avg('dg_fuel_efficiency_kwh_per_ltr'),
            cost_per_kwh_dg=Avg('cost_per_kwh_dg'),
            cost_per_kwh_solar=Avg('cost_per_kwh_solar'),
            cost_savings_from_solar=Sum('cost_savings_from_solar')
        ).order_by('year')

        for entry in entries:
            labels.append(str(int(entry['year'])))
            for key in graph_data:
                graph_data[key].append(float(entry.get(key) or 0))

    current_graph_data = graph_data.get(selected_graph, [])

    graph_configs = {
        'electricity_drawn_from_grid': {
            'title': 'Electricity drawn from GRID/MSEB (kWh)',
            'label': 'GRID/MSEB Electricity (kWh)',
            'color': '#0066cc'
        },
        'electricity_generated_by_diesel_generators': {
            'title': 'Electricity generated by Diesel Generators (kWh)',
            'label': 'DG Electricity (kWh)',
            'color': '#ff8c00'
        },
        'total_electricity_grid_dg': {
            'title': 'Total Electricity GRID + DG (kWh)',
            'label': 'GRID + DG (kWh)',
            'color': '#1e7e34'
        },
        'electricity_generated_by_solar_plant': {
            'title': 'Electricity Generated by Solar Plant (kWh)',
            'label': 'Solar Electricity (kWh)',
            'color': '#f39c12'
        },
        'total_electricity_grid_dg_solar': {
            'title': 'Total Electricity GRID + DG + SOLAR (kWh)',
            'label': 'GRID + DG + SOLAR (kWh)',
            'color': '#20c997'
        },
        'cost_of_diesel_per_ltr': {
            'title': 'Cost of Diesel / litre (Rs)',
            'label': 'Diesel Cost (Rs/litre)',
            'color': '#d63384'
        },
        'per_kwh_cost_cumulative_grid_mseb': {
            'title': 'Per kWh cost (cumulative) of electricity from Grid/MSEB (Rs)',
            'label': 'Per kWh GRID/MSEB Cost (Rs)',
            'color': '#6610f2'
        },
        'total_cost_grid_mseb': {
            'title': 'Total Cost of Electricity drawn from GRID/MSEB (Rs)',
            'label': 'Total GRID/MSEB Cost (Rs)',
            'color': '#0d6efd'
        },
        'dg_fuel_efficiency': {
            'title': 'DG Fuel Efficiency (kWh / litre)',
            'label': 'DG Fuel Efficiency (kWh/litre)',
            'color': '#fd7e14'
        },
        'cost_per_kwh_dg': {
            'title': 'Cost of Electricity generated by DG (Rs/kWh)',
            'label': 'DG Cost (Rs/kWh)',
            'color': '#198754'
        },
        'cost_per_kwh_solar': {
            'title': 'Cost of Electricity Generated by Solar Plant (as per PPA) (Rs/kWh)',
            'label': 'Solar Cost (Rs/kWh)',
            'color': '#0dcaf0'
        },
        'cost_savings_from_solar': {
            'title': 'Cost Savings from Solar PPA (Rs)',
            'label': 'Solar Savings (Rs)',
            'color': '#20c997'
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

    return render(request, 'unit3/energy_fuel_graphs_unit3.html', context)


def _get_available_entries(request):
    comparison_type = request.POST.get('comparison_type')
    entries = []

    if comparison_type == 'day':
        dates = EnergyFuel_unit3_model.objects.values_list('date', flat=True).distinct().order_by('-date')
        entries = [{'value': str(d), 'label': d.strftime('%A, %B %d, %Y')} for d in dates]

    elif comparison_type == 'week':
        all_entries = EnergyFuel_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = EnergyFuel_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = EnergyFuel_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        years = EnergyFuel_unit3_model.objects.extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values_list('year', flat=True).distinct().order_by('-year')
        entries = [{'value': str(int(y)), 'label': str(int(y))} for y in years]

    return JsonResponse({'entries': entries})


def _get_comparison_data(request):
    try:
        comparison_entries_json = request.POST.get('comparison_entries', '[]')
        comparison_entries = json.loads(comparison_entries_json)
        comparison_data = []

        graph_labels = {
            'electricity_drawn_from_grid': 'Electricity drawn from GRID/MSEB (kWh)',
            'electricity_generated_by_diesel_generators': 'Electricity generated by Diesel Generators (kWh)',
            'total_electricity_grid_dg': 'Total Electricity GRID + DG (kWh)',
            'electricity_generated_by_solar_plant': 'Electricity Generated by Solar Plant (kWh)',
            'total_electricity_grid_dg_solar': 'Total Electricity GRID + DG + SOLAR (kWh)',
            'cost_of_diesel_per_ltr': 'Cost of Diesel / litre (Rs)',
            'per_kwh_cost_cumulative_grid_mseb': 'Per kWh cost (cumulative) of electricity from Grid/MSEB (Rs)',
            'total_cost_grid_mseb': 'Total Cost of Electricity drawn from GRID/MSEB (Rs)',
            'dg_fuel_efficiency': 'DG Fuel Efficiency (kWh / litre)',
            'cost_per_kwh_dg': 'Cost of Electricity generated by DG (Rs/kWh)',
            'cost_per_kwh_solar': 'Cost of Electricity Generated by Solar Plant (as per PPA) (Rs/kWh)',
            'cost_savings_from_solar': 'Cost Savings from Solar PPA (Rs)'
        }

        for entry in comparison_entries:
            entry_type = entry.get('type')
            entry_value = str(entry.get('value'))
            label = entry.get('label')
            graph_type = entry.get('graph', 'electricity_drawn_from_grid')
            graph_label = entry.get('graphLabel', graph_labels.get(graph_type, 'Unknown'))
            data_value = 0

            if entry_type == 'day':
                try:
                    day_date = datetime.strptime(entry_value, '%Y-%m-%d').date()
                except (ValueError, AttributeError):
                    continue
                day_data = EnergyFuel_unit3_model.objects.filter(date=day_date).first()
                if day_data:
                    data_value = float(_get_field_value(day_data, graph_type))

            elif entry_type == 'week':
                try:
                    iso_year, iso_week = map(int, entry_value.split('-W'))
                except (ValueError, AttributeError):
                    continue
                week_start = datetime.strptime(f"{iso_year}-W{iso_week:02d}-1", "%Y-W%W-%w").date()
                week_end = week_start + timedelta(days=6)
                week_entries = EnergyFuel_unit3_model.objects.filter(date__range=[week_start, week_end])
                aggregate = week_entries.aggregate(value=_get_aggregated_field(graph_type))
                data_value = float(aggregate['value'] or 0)

            elif entry_type == 'month':
                try:
                    month_date = datetime.strptime(entry_value, '%Y-%m')
                except ValueError:
                    continue
                month_start = month_date.replace(day=1)
                if month_date.month == 12:
                    month_end = month_date.replace(year=month_date.year + 1, month=1, day=1) - timedelta(days=1)
                else:
                    month_end = month_date.replace(month=month_date.month + 1, day=1) - timedelta(days=1)
                month_entries = EnergyFuel_unit3_model.objects.filter(date__range=[month_start, month_end])
                aggregate = month_entries.aggregate(value=_get_aggregated_field(graph_type))
                data_value = float(aggregate['value'] or 0)

            elif entry_type == 'quarter':
                try:
                    year, quarter = entry_value.split('-Q')
                    year = int(year)
                    quarter = int(quarter)
                except (ValueError, AttributeError):
                    continue
                quarter_months = {
                    1: [4, 5, 6],
                    2: [7, 8, 9],
                    3: [10, 11, 12],
                    4: [1, 2, 3]
                }
                target_months = quarter_months.get(quarter, [])
                quarter_entries = EnergyFuel_unit3_model.objects.filter(
                    date__year=year,
                    date__month__in=target_months
                )
                aggregate = quarter_entries.aggregate(value=_get_aggregated_field(graph_type))
                data_value = float(aggregate['value'] or 0)

            elif entry_type == 'year':
                try:
                    year = int(entry_value)
                except (ValueError, TypeError):
                    continue
                year_entries = EnergyFuel_unit3_model.objects.filter(date__year=year)
                aggregate = year_entries.aggregate(value=_get_aggregated_field(graph_type))
                data_value = float(aggregate['value'] or 0)

            if data_value >= 0 or data_value == 0:
                comparison_data.append({
                    'label': label,
                    'value': data_value,
                    'graphLabel': graph_label,
                    'graph': graph_type,
                    'periodType': entry_type
                })

        return JsonResponse({'success': True, 'comparison_data': comparison_data})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


def _get_field_value(obj, field_name):
    field_mapping = {
        'electricity_drawn_from_grid': 'grid_electricity_kwh',
        'electricity_generated_by_diesel_generators': 'dg_generated_kwh',
        'total_electricity_grid_dg': 'total_grid_plus_dg_kwh',
        'electricity_generated_by_solar_plant': 'solar_generated_kwh',
        'total_electricity_grid_dg_solar': 'total_grid_dg_solar_kwh',
        'cost_of_diesel_per_ltr': 'diesel_cost_per_ltr',
        'per_kwh_cost_cumulative_grid_mseb': 'grid_per_kwh_cost_cumulative',
        'total_cost_grid_mseb': 'total_cost_grid_mseb',
        'dg_fuel_efficiency': 'dg_fuel_efficiency_kwh_per_ltr',
        'cost_per_kwh_dg': 'cost_per_kwh_dg',
        'cost_per_kwh_solar': 'cost_per_kwh_solar',
        'cost_savings_from_solar': 'cost_savings_from_solar'
    }
    actual_field = field_mapping.get(field_name, field_name)
    return float(getattr(obj, actual_field, 0) or 0)


def _get_aggregated_field(field_name):
    avg_fields = {
        'cost_of_diesel_per_ltr',
        'per_kwh_cost_cumulative_grid_mseb',
        'dg_fuel_efficiency',
        'cost_per_kwh_dg',
        'cost_per_kwh_solar'
    }
    field_mapping = {
        'electricity_drawn_from_grid': 'grid_electricity_kwh',
        'electricity_generated_by_diesel_generators': 'dg_generated_kwh',
        'total_electricity_grid_dg': 'total_grid_plus_dg_kwh',
        'electricity_generated_by_solar_plant': 'solar_generated_kwh',
        'total_electricity_grid_dg_solar': 'total_grid_dg_solar_kwh',
        'cost_of_diesel_per_ltr': 'diesel_cost_per_ltr',
        'per_kwh_cost_cumulative_grid_mseb': 'grid_per_kwh_cost_cumulative',
        'total_cost_grid_mseb': 'total_cost_grid_mseb',
        'dg_fuel_efficiency': 'dg_fuel_efficiency_kwh_per_ltr',
        'cost_per_kwh_dg': 'cost_per_kwh_dg',
        'cost_per_kwh_solar': 'cost_per_kwh_solar',
        'cost_savings_from_solar': 'cost_savings_from_solar'
    }
    actual_field = field_mapping.get(field_name, field_name)
    return Avg(actual_field) if field_name in avg_fields else Sum(actual_field)
