from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.db.models import Sum, Avg
from datetime import datetime, timedelta
from unit3_forms.models.models_unit3 import DG_unit3_model
import json


@require_http_methods(["GET", "POST"])
def dg_graphs_unit3(request):
    action = request.GET.get('action') or request.POST.get('action')

    if action == 'get_available_entries':
        return _get_available_entries(request)
    elif action == 'get_comparison_data':
        return _get_comparison_data(request)

    start_date = request.GET.get('start_date') or request.POST.get('start_date')
    end_date = request.GET.get('end_date') or request.POST.get('end_date')
    time_period = request.GET.get('time_period', 'day') or request.POST.get('time_period', 'day')
    selected_graph = request.GET.get('graph', 'dg1_diesel_level_pct') or request.POST.get('graph', 'dg1_diesel_level_pct')

    if not end_date:
        end_date = datetime.now().date()
    else:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()

    if not start_date:
        start_date = end_date - timedelta(days=30)
    else:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()

    labels = []
    graph_data = {
        'dg1_diesel_level_pct': [],
        'dg2_diesel_level_pct': [],
        'dg1_diesel_refilled_ltr': [],
        'dg2_diesel_refilled_ltr': [],
        'dg1_total_runhours': [],
        'dg2_total_runhours': [],
        'dg1_daily_runhour_diesel_available_ltr': [],
        'dg2_daily_runhour_diesel_available_ltr': [],
        'dg1_kwh': [],
        'dg2_kwh': [],
        'total_energy_generated_by_dgs': [],
        'dg1_diesel_consumed_lit': [],
        'dg2_diesel_consumed_lit': [],
        'dg1_fuel_efficiency_kwh_per_lit': [],
        'dg2_fuel_efficiency_kwh_per_lit': [],
        'overall_dg_fuel_efficiency': [],
        'co2_dg1_tco2': [],
        'co2_dg2_tco2': [],
        'total_co2_from_dgs': []
    }

    if time_period == 'day':
        data = DG_unit3_model.objects.filter(date__range=[start_date, end_date]).order_by('date')
        for entry in data:
            labels.append(entry.date.strftime('%Y-%m-%d'))
            graph_data['dg1_diesel_level_pct'].append(float(entry.dg1_diesel_level_pct or 0))
            graph_data['dg2_diesel_level_pct'].append(float(entry.dg2_diesel_level_pct or 0))
            graph_data['dg1_diesel_refilled_ltr'].append(float(entry.dg1_diesel_refilled_ltr or 0))
            graph_data['dg2_diesel_refilled_ltr'].append(float(entry.dg2_diesel_refilled_ltr or 0))
            graph_data['dg1_total_runhours'].append(float(entry.dg1_total_runhours or 0))
            graph_data['dg2_total_runhours'].append(float(entry.dg2_total_runhours or 0))
            graph_data['dg1_daily_runhour_diesel_available_ltr'].append(float(entry.dg1_daily_runhour_diesel_available_ltr or 0))
            graph_data['dg2_daily_runhour_diesel_available_ltr'].append(float(entry.dg2_daily_runhour_diesel_available_ltr or 0))
            graph_data['dg1_kwh'].append(float(entry.dg1_kwh or 0))
            graph_data['dg2_kwh'].append(float(entry.dg2_kwh or 0))
            graph_data['total_energy_generated_by_dgs'].append(float(entry.total_energy_generated_by_dgs or 0))
            graph_data['dg1_diesel_consumed_lit'].append(float(entry.dg1_diesel_consumed_lit or 0))
            graph_data['dg2_diesel_consumed_lit'].append(float(entry.dg2_diesel_consumed_lit or 0))
            graph_data['dg1_fuel_efficiency_kwh_per_lit'].append(float(entry.dg1_fuel_efficiency_kwh_per_lit or 0))
            graph_data['dg2_fuel_efficiency_kwh_per_lit'].append(float(entry.dg2_fuel_efficiency_kwh_per_lit or 0))
            graph_data['overall_dg_fuel_efficiency'].append(float(entry.overall_dg_fuel_efficiency or 0))
            graph_data['co2_dg1_tco2'].append(float(entry.co2_dg1_tco2 or 0))
            graph_data['co2_dg2_tco2'].append(float(entry.co2_dg2_tco2 or 0))
            graph_data['total_co2_from_dgs'].append(float(entry.total_co2_from_dgs or 0))

    elif time_period == 'month':
        data = DG_unit3_model.objects.filter(date__range=[start_date, end_date]).extra(
            select={'month': 'EXTRACT(MONTH FROM date)', 'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year', 'month').annotate(
            dg1_diesel_level_pct=Avg('dg1_diesel_level_pct'),
            dg2_diesel_level_pct=Avg('dg2_diesel_level_pct'),
            dg1_diesel_refilled_ltr=Sum('dg1_diesel_refilled_ltr'),
            dg2_diesel_refilled_ltr=Sum('dg2_diesel_refilled_ltr'),
            dg1_total_runhours=Sum('dg1_total_runhours'),
            dg2_total_runhours=Sum('dg2_total_runhours'),
            dg1_daily_runhour_diesel_available_ltr=Sum('dg1_daily_runhour_diesel_available_ltr'),
            dg2_daily_runhour_diesel_available_ltr=Sum('dg2_daily_runhour_diesel_available_ltr'),
            dg1_kwh=Sum('dg1_kwh'),
            dg2_kwh=Sum('dg2_kwh'),
            total_energy_generated_by_dgs=Sum('total_energy_generated_by_dgs'),
            dg1_diesel_consumed_lit=Sum('dg1_diesel_consumed_lit'),
            dg2_diesel_consumed_lit=Sum('dg2_diesel_consumed_lit'),
            dg1_fuel_efficiency_kwh_per_lit=Avg('dg1_fuel_efficiency_kwh_per_lit'),
            dg2_fuel_efficiency_kwh_per_lit=Avg('dg2_fuel_efficiency_kwh_per_lit'),
            overall_dg_fuel_efficiency=Avg('overall_dg_fuel_efficiency'),
            co2_dg1_tco2=Sum('co2_dg1_tco2'),
            co2_dg2_tco2=Sum('co2_dg2_tco2'),
            total_co2_from_dgs=Sum('total_co2_from_dgs')
        ).order_by('year', 'month')

        for entry in data:
            labels.append(f"{int(entry['month'])}/{int(entry['year'])}")
            graph_data['dg1_diesel_level_pct'].append(float(entry['dg1_diesel_level_pct'] or 0))
            graph_data['dg2_diesel_level_pct'].append(float(entry['dg2_diesel_level_pct'] or 0))
            graph_data['dg1_diesel_refilled_ltr'].append(float(entry['dg1_diesel_refilled_ltr'] or 0))
            graph_data['dg2_diesel_refilled_ltr'].append(float(entry['dg2_diesel_refilled_ltr'] or 0))
            graph_data['dg1_total_runhours'].append(float(entry['dg1_total_runhours'] or 0))
            graph_data['dg2_total_runhours'].append(float(entry['dg2_total_runhours'] or 0))
            graph_data['dg1_daily_runhour_diesel_available_ltr'].append(float(entry['dg1_daily_runhour_diesel_available_ltr'] or 0))
            graph_data['dg2_daily_runhour_diesel_available_ltr'].append(float(entry['dg2_daily_runhour_diesel_available_ltr'] or 0))
            graph_data['dg1_kwh'].append(float(entry['dg1_kwh'] or 0))
            graph_data['dg2_kwh'].append(float(entry['dg2_kwh'] or 0))
            graph_data['total_energy_generated_by_dgs'].append(float(entry['total_energy_generated_by_dgs'] or 0))
            graph_data['dg1_diesel_consumed_lit'].append(float(entry['dg1_diesel_consumed_lit'] or 0))
            graph_data['dg2_diesel_consumed_lit'].append(float(entry['dg2_diesel_consumed_lit'] or 0))
            graph_data['dg1_fuel_efficiency_kwh_per_lit'].append(float(entry['dg1_fuel_efficiency_kwh_per_lit'] or 0))
            graph_data['dg2_fuel_efficiency_kwh_per_lit'].append(float(entry['dg2_fuel_efficiency_kwh_per_lit'] or 0))
            graph_data['overall_dg_fuel_efficiency'].append(float(entry['overall_dg_fuel_efficiency'] or 0))
            graph_data['co2_dg1_tco2'].append(float(entry['co2_dg1_tco2'] or 0))
            graph_data['co2_dg2_tco2'].append(float(entry['co2_dg2_tco2'] or 0))
            graph_data['total_co2_from_dgs'].append(float(entry['total_co2_from_dgs'] or 0))

    elif time_period in ['quarter-1', 'quarter-2', 'quarter-3', 'quarter-4']:
        quarter_months = {
            'quarter-1': [4, 5, 6],
            'quarter-2': [7, 8, 9],
            'quarter-3': [10, 11, 12],
            'quarter-4': [1, 2, 3]
        }
        target_months = quarter_months[time_period]
        all_entries = DG_unit3_model.objects.filter(date__range=[start_date, end_date]).order_by('date')
        quarters_by_year = {}
        for entry in all_entries:
            if entry.date.month in target_months:
                year = entry.date.year
                if year not in quarters_by_year:
                    quarters_by_year[year] = {
                        'dg1_diesel_level_pct': [],
                        'dg2_diesel_level_pct': [],
                        'dg1_diesel_refilled_ltr': [],
                        'dg2_diesel_refilled_ltr': [],
                        'dg1_total_runhours': [],
                        'dg2_total_runhours': [],
                        'dg1_daily_runhour_diesel_available_ltr': [],
                        'dg2_daily_runhour_diesel_available_ltr': [],
                        'dg1_kwh': [],
                        'dg2_kwh': [],
                        'total_energy_generated_by_dgs': [],
                        'dg1_diesel_consumed_lit': [],
                        'dg2_diesel_consumed_lit': [],
                        'dg1_fuel_efficiency_kwh_per_lit': [],
                        'dg2_fuel_efficiency_kwh_per_lit': [],
                        'overall_dg_fuel_efficiency': [],
                        'co2_dg1_tco2': [],
                        'co2_dg2_tco2': [],
                        'total_co2_from_dgs': []
                    }
                quarters_by_year[year]['dg1_diesel_level_pct'].append(float(entry.dg1_diesel_level_pct or 0))
                quarters_by_year[year]['dg2_diesel_level_pct'].append(float(entry.dg2_diesel_level_pct or 0))
                quarters_by_year[year]['dg1_diesel_refilled_ltr'].append(float(entry.dg1_diesel_refilled_ltr or 0))
                quarters_by_year[year]['dg2_diesel_refilled_ltr'].append(float(entry.dg2_diesel_refilled_ltr or 0))
                quarters_by_year[year]['dg1_total_runhours'].append(float(entry.dg1_total_runhours or 0))
                quarters_by_year[year]['dg2_total_runhours'].append(float(entry.dg2_total_runhours or 0))
                quarters_by_year[year]['dg1_daily_runhour_diesel_available_ltr'].append(float(entry.dg1_daily_runhour_diesel_available_ltr or 0))
                quarters_by_year[year]['dg2_daily_runhour_diesel_available_ltr'].append(float(entry.dg2_daily_runhour_diesel_available_ltr or 0))
                quarters_by_year[year]['dg1_kwh'].append(float(entry.dg1_kwh or 0))
                quarters_by_year[year]['dg2_kwh'].append(float(entry.dg2_kwh or 0))
                quarters_by_year[year]['total_energy_generated_by_dgs'].append(float(entry.total_energy_generated_by_dgs or 0))
                quarters_by_year[year]['dg1_diesel_consumed_lit'].append(float(entry.dg1_diesel_consumed_lit or 0))
                quarters_by_year[year]['dg2_diesel_consumed_lit'].append(float(entry.dg2_diesel_consumed_lit or 0))
                quarters_by_year[year]['dg1_fuel_efficiency_kwh_per_lit'].append(float(entry.dg1_fuel_efficiency_kwh_per_lit or 0))
                quarters_by_year[year]['dg2_fuel_efficiency_kwh_per_lit'].append(float(entry.dg2_fuel_efficiency_kwh_per_lit or 0))
                quarters_by_year[year]['overall_dg_fuel_efficiency'].append(float(entry.overall_dg_fuel_efficiency or 0))
                quarters_by_year[year]['co2_dg1_tco2'].append(float(entry.co2_dg1_tco2 or 0))
                quarters_by_year[year]['co2_dg2_tco2'].append(float(entry.co2_dg2_tco2 or 0))
                quarters_by_year[year]['total_co2_from_dgs'].append(float(entry.total_co2_from_dgs or 0))

        for year in sorted(quarters_by_year.keys()):
            labels.append(f"{time_period.replace('quarter-', 'Q')} {year}")
            quarter_values = quarters_by_year[year]
            graph_data['dg1_diesel_level_pct'].append(float(sum(quarter_values['dg1_diesel_level_pct']) / len(quarter_values['dg1_diesel_level_pct']) if quarter_values['dg1_diesel_level_pct'] else 0))
            graph_data['dg2_diesel_level_pct'].append(float(sum(quarter_values['dg2_diesel_level_pct']) / len(quarter_values['dg2_diesel_level_pct']) if quarter_values['dg2_diesel_level_pct'] else 0))
            graph_data['dg1_diesel_refilled_ltr'].append(float(sum(quarter_values['dg1_diesel_refilled_ltr'])))
            graph_data['dg2_diesel_refilled_ltr'].append(float(sum(quarter_values['dg2_diesel_refilled_ltr'])))
            graph_data['dg1_total_runhours'].append(float(sum(quarter_values['dg1_total_runhours'])))
            graph_data['dg2_total_runhours'].append(float(sum(quarter_values['dg2_total_runhours'])))
            graph_data['dg1_daily_runhour_diesel_available_ltr'].append(float(sum(quarter_values['dg1_daily_runhour_diesel_available_ltr'])))
            graph_data['dg2_daily_runhour_diesel_available_ltr'].append(float(sum(quarter_values['dg2_daily_runhour_diesel_available_ltr'])))
            graph_data['dg1_kwh'].append(float(sum(quarter_values['dg1_kwh'])))
            graph_data['dg2_kwh'].append(float(sum(quarter_values['dg2_kwh'])))
            graph_data['total_energy_generated_by_dgs'].append(float(sum(quarter_values['total_energy_generated_by_dgs'])))
            graph_data['dg1_diesel_consumed_lit'].append(float(sum(quarter_values['dg1_diesel_consumed_lit'])))
            graph_data['dg2_diesel_consumed_lit'].append(float(sum(quarter_values['dg2_diesel_consumed_lit'])))
            graph_data['dg1_fuel_efficiency_kwh_per_lit'].append(float(sum(quarter_values['dg1_fuel_efficiency_kwh_per_lit']) / len(quarter_values['dg1_fuel_efficiency_kwh_per_lit']) if quarter_values['dg1_fuel_efficiency_kwh_per_lit'] else 0))
            graph_data['dg2_fuel_efficiency_kwh_per_lit'].append(float(sum(quarter_values['dg2_fuel_efficiency_kwh_per_lit']) / len(quarter_values['dg2_fuel_efficiency_kwh_per_lit']) if quarter_values['dg2_fuel_efficiency_kwh_per_lit'] else 0))
            graph_data['overall_dg_fuel_efficiency'].append(float(sum(quarter_values['overall_dg_fuel_efficiency']) / len(quarter_values['overall_dg_fuel_efficiency']) if quarter_values['overall_dg_fuel_efficiency'] else 0))
            graph_data['co2_dg1_tco2'].append(float(sum(quarter_values['co2_dg1_tco2'])))
            graph_data['co2_dg2_tco2'].append(float(sum(quarter_values['co2_dg2_tco2'])))
            graph_data['total_co2_from_dgs'].append(float(sum(quarter_values['total_co2_from_dgs'])))

    elif time_period == 'year':
        data = DG_unit3_model.objects.filter(date__range=[start_date, end_date]).extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year').annotate(
            dg1_diesel_level_pct=Avg('dg1_diesel_level_pct'),
            dg2_diesel_level_pct=Avg('dg2_diesel_level_pct'),
            dg1_diesel_refilled_ltr=Sum('dg1_diesel_refilled_ltr'),
            dg2_diesel_refilled_ltr=Sum('dg2_diesel_refilled_ltr'),
            dg1_total_runhours=Sum('dg1_total_runhours'),
            dg2_total_runhours=Sum('dg2_total_runhours'),
            dg1_daily_runhour_diesel_available_ltr=Sum('dg1_daily_runhour_diesel_available_ltr'),
            dg2_daily_runhour_diesel_available_ltr=Sum('dg2_daily_runhour_diesel_available_ltr'),
            dg1_kwh=Sum('dg1_kwh'),
            dg2_kwh=Sum('dg2_kwh'),
            total_energy_generated_by_dgs=Sum('total_energy_generated_by_dgs'),
            dg1_diesel_consumed_lit=Sum('dg1_diesel_consumed_lit'),
            dg2_diesel_consumed_lit=Sum('dg2_diesel_consumed_lit'),
            dg1_fuel_efficiency_kwh_per_lit=Avg('dg1_fuel_efficiency_kwh_per_lit'),
            dg2_fuel_efficiency_kwh_per_lit=Avg('dg2_fuel_efficiency_kwh_per_lit'),
            overall_dg_fuel_efficiency=Avg('overall_dg_fuel_efficiency'),
            co2_dg1_tco2=Sum('co2_dg1_tco2'),
            co2_dg2_tco2=Sum('co2_dg2_tco2'),
            total_co2_from_dgs=Sum('total_co2_from_dgs')
        ).order_by('year')

        for entry in data:
            labels.append(str(int(entry['year'])))
            graph_data['dg1_diesel_level_pct'].append(float(entry['dg1_diesel_level_pct'] or 0))
            graph_data['dg2_diesel_level_pct'].append(float(entry['dg2_diesel_level_pct'] or 0))
            graph_data['dg1_diesel_refilled_ltr'].append(float(entry['dg1_diesel_refilled_ltr'] or 0))
            graph_data['dg2_diesel_refilled_ltr'].append(float(entry['dg2_diesel_refilled_ltr'] or 0))
            graph_data['dg1_total_runhours'].append(float(entry['dg1_total_runhours'] or 0))
            graph_data['dg2_total_runhours'].append(float(entry['dg2_total_runhours'] or 0))
            graph_data['dg1_daily_runhour_diesel_available_ltr'].append(float(entry['dg1_daily_runhour_diesel_available_ltr'] or 0))
            graph_data['dg2_daily_runhour_diesel_available_ltr'].append(float(entry['dg2_daily_runhour_diesel_available_ltr'] or 0))
            graph_data['dg1_kwh'].append(float(entry['dg1_kwh'] or 0))
            graph_data['dg2_kwh'].append(float(entry['dg2_kwh'] or 0))
            graph_data['total_energy_generated_by_dgs'].append(float(entry['total_energy_generated_by_dgs'] or 0))
            graph_data['dg1_diesel_consumed_lit'].append(float(entry['dg1_diesel_consumed_lit'] or 0))
            graph_data['dg2_diesel_consumed_lit'].append(float(entry['dg2_diesel_consumed_lit'] or 0))
            graph_data['dg1_fuel_efficiency_kwh_per_lit'].append(float(entry['dg1_fuel_efficiency_kwh_per_lit'] or 0))
            graph_data['dg2_fuel_efficiency_kwh_per_lit'].append(float(entry['dg2_fuel_efficiency_kwh_per_lit'] or 0))
            graph_data['overall_dg_fuel_efficiency'].append(float(entry['overall_dg_fuel_efficiency'] or 0))
            graph_data['co2_dg1_tco2'].append(float(entry['co2_dg1_tco2'] or 0))
            graph_data['co2_dg2_tco2'].append(float(entry['co2_dg2_tco2'] or 0))
            graph_data['total_co2_from_dgs'].append(float(entry['total_co2_from_dgs'] or 0))

    current_graph_data = graph_data.get(selected_graph, [])

    graph_configs = {
        'dg1_diesel_level_pct': {'title': 'DG-1 Diesel Level (%)', 'label': 'DG-1 Diesel Level (%)', 'color': '#FF6384'},
        'dg2_diesel_level_pct': {'title': 'DG-2 Diesel Level (%)', 'label': 'DG-2 Diesel Level (%)', 'color': '#36A2EB'},
        'dg1_diesel_refilled_ltr': {'title': 'DG-1 Diesel Refilled (ltr)', 'label': 'DG-1 Diesel Refilled (ltr)', 'color': '#FF9F40'},
        'dg2_diesel_refilled_ltr': {'title': 'DG-2 Diesel Refilled (ltr)', 'label': 'DG-2 Diesel Refilled (ltr)', 'color': '#4BC0C0'},
        'dg1_total_runhours': {'title': 'DG-1 Runhours (hh:mm)', 'label': 'DG-1 Runhours', 'color': '#9966FF'},
        'dg2_total_runhours': {'title': 'DG-2 Runhours (hh:mm)', 'label': 'DG-2 Runhours', 'color': '#FFCD56'},
        'dg1_daily_runhour_diesel_available_ltr': {'title': 'DG-1 Approximate Diesel Available (ltr)', 'label': 'DG-1 Diesel Available', 'color': '#8A2BE2'},
        'dg2_daily_runhour_diesel_available_ltr': {'title': 'DG-2 Approximate Diesel Available (ltr)', 'label': 'DG-2 Diesel Available', 'color': '#3CB371'},
        'dg1_kwh': {'title': 'DG-1 (kWh) Generated', 'label': 'DG-1 kWh Generated', 'color': '#FF6B6B'},
        'dg2_kwh': {'title': 'DG-2 (kWh) Generated', 'label': 'DG-2 kWh Generated', 'color': '#00A699'},
        'total_energy_generated_by_dgs': {'title': 'Total Energy Generated by DGs', 'label': 'Total DG Energy', 'color': '#4D5BCE'},
        'dg1_diesel_consumed_lit': {'title': 'DG-1 Diesel Consumed (lit)', 'label': 'DG-1 Diesel Consumed', 'color': '#FFA600'},
        'dg2_diesel_consumed_lit': {'title': 'DG-2 Diesel Consumed (lit)', 'label': 'DG-2 Diesel Consumed', 'color': '#008B8B'},
        'dg1_fuel_efficiency_kwh_per_lit': {'title': 'DG-1 Fuel Efficiency (kWh / litre)', 'label': 'DG-1 Fuel Efficiency', 'color': '#C71585'},
        'dg2_fuel_efficiency_kwh_per_lit': {'title': 'DG-2 Fuel Efficiency (kWh / litre)', 'label': 'DG-2 Fuel Efficiency', 'color': '#20B2AA'},
        'overall_dg_fuel_efficiency': {'title': 'Overall DG Fuel Efficiency', 'label': 'Overall Fuel Efficiency', 'color': '#663399'},
        'co2_dg1_tco2': {'title': 'CO2 Emissions from DG-1 (tCO2)', 'label': 'CO2 DG-1', 'color': '#A52A2A'},
        'co2_dg2_tco2': {'title': 'CO2 Emissions from DG-2 (tCO2)', 'label': 'CO2 DG-2', 'color': '#FF4500'},
        'total_co2_from_dgs': {'title': 'Total CO2 Emissions from DGs', 'label': 'Total DG CO2', 'color': '#2E8B57'}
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

    return render(request, 'unit3/dg_graphs_unit3.html', context)


def _get_available_entries(request):
    comparison_type = request.POST.get('comparison_type')
    entries = []

    if comparison_type == 'day':
        dates = DG_unit3_model.objects.values_list('date', flat=True).distinct().order_by('-date')
        entries = [{'value': str(d), 'label': d.strftime('%A, %B %d, %Y')} for d in dates]

    elif comparison_type == 'week':
        all_entries = DG_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = DG_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = DG_unit3_model.objects.all().order_by('-date').values_list('date', flat=True)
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
        years = DG_unit3_model.objects.extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values_list('year', flat=True).distinct().order_by('-year')
        entries = [{'value': str(int(y)), 'label': str(int(y))} for y in years]

    return JsonResponse({'entries': entries})


def _get_comparison_data(request):
    try:
        comparison_entries_json = request.POST.get('comparison_entries', '[]')
        comparison_entries = json.loads(comparison_entries_json)
        comparison_data = []

        print(f"\n{'='*80}")
        print(f"DEBUG: Received {len(comparison_entries)} entries")

        for entry in comparison_entries:
            entry_type = entry.get('type')
            entry_value = str(entry.get('value'))
            graph_type = entry.get('graph', 'dg1_diesel_level_pct')
            label = entry.get('label')
            graph_label = entry.get('graphLabel') or graph_type
            value = 0

            if entry_type == 'day':
                try:
                    day_date = datetime.strptime(entry_value, '%Y-%m-%d').date()
                    day_data = DG_unit3_model.objects.filter(date=day_date).first()
                    if day_data:
                        value = float(_get_field_value(day_data, graph_type))
                except Exception:
                    continue

            elif entry_type == 'week':
                try:
                    iso_year, iso_week = map(int, entry_value.split('-W'))
                    week_start = datetime.strptime(f"{iso_year}-W{iso_week:02d}-1", "%Y-W%W-%w").date()
                    week_end = week_start + timedelta(days=6)
                    week_entries = DG_unit3_model.objects.filter(date__range=[week_start, week_end])
                except Exception:
                    continue
                if graph_type in ['dg1_diesel_level_pct', 'dg2_diesel_level_pct', 'dg1_fuel_efficiency_kwh_per_lit', 'dg2_fuel_efficiency_kwh_per_lit', 'overall_dg_fuel_efficiency']:
                    aggregate = week_entries.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                else:
                    aggregate = week_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                value = float(aggregate['value'] or 0)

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
                month_entries = DG_unit3_model.objects.filter(date__range=[month_start, month_end])
                if graph_type in ['dg1_diesel_level_pct', 'dg2_diesel_level_pct', 'dg1_fuel_efficiency_kwh_per_lit', 'dg2_fuel_efficiency_kwh_per_lit', 'overall_dg_fuel_efficiency']:
                    aggregate = month_entries.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                else:
                    aggregate = month_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                value = float(aggregate['value'] or 0)

            elif entry_type == 'quarter':
                try:
                    year, quarter = entry_value.split('-Q')
                    year = int(year)
                    quarter = int(quarter)
                except Exception:
                    continue
                quarter_months = {
                    1: [4, 5, 6],
                    2: [7, 8, 9],
                    3: [10, 11, 12],
                    4: [1, 2, 3]
                }
                target_months = quarter_months.get(quarter, [])
                quarter_entries = DG_unit3_model.objects.filter(date__year=year, date__month__in=target_months)
                if graph_type in ['dg1_diesel_level_pct', 'dg2_diesel_level_pct', 'dg1_fuel_efficiency_kwh_per_lit', 'dg2_fuel_efficiency_kwh_per_lit', 'overall_dg_fuel_efficiency']:
                    aggregate = quarter_entries.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                else:
                    aggregate = quarter_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                value = float(aggregate['value'] or 0)

            elif entry_type == 'year':
                try:
                    year = int(entry_value)
                except Exception:
                    continue
                year_entries = DG_unit3_model.objects.filter(date__year=year)
                if graph_type in ['dg1_diesel_level_pct', 'dg2_diesel_level_pct', 'dg1_fuel_efficiency_kwh_per_lit', 'dg2_fuel_efficiency_kwh_per_lit', 'overall_dg_fuel_efficiency']:
                    aggregate = year_entries.aggregate(value=Avg(field_mapping.get(graph_type, graph_type)))
                else:
                    aggregate = year_entries.aggregate(value=Sum(field_mapping.get(graph_type, graph_type)))
                value = float(aggregate['value'] or 0)

            if value >= 0 or value == 0:
                comparison_data.append({
                    'label': label,
                    'value': value,
                    'graphLabel': graph_label,
                    'graph': graph_type,
                    'periodType': entry_type
                })

        return JsonResponse({'success': True, 'comparison_data': comparison_data})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


def _get_field_value(obj, field_name):
    field_mapping = {
        'dg1_diesel_level_pct': 'dg1_diesel_level_pct',
        'dg2_diesel_level_pct': 'dg2_diesel_level_pct',
        'dg1_diesel_refilled_ltr': 'dg1_diesel_refilled_ltr',
        'dg2_diesel_refilled_ltr': 'dg2_diesel_refilled_ltr',
        'dg1_total_runhours': 'dg1_total_runhours',
        'dg2_total_runhours': 'dg2_total_runhours',
        'dg1_daily_runhour_diesel_available_ltr': 'dg1_daily_runhour_diesel_available_ltr',
        'dg2_daily_runhour_diesel_available_ltr': 'dg2_daily_runhour_diesel_available_ltr',
        'dg1_kwh': 'dg1_kwh',
        'dg2_kwh': 'dg2_kwh',
        'total_energy_generated_by_dgs': 'total_energy_generated_by_dgs',
        'dg1_diesel_consumed_lit': 'dg1_diesel_consumed_lit',
        'dg2_diesel_consumed_lit': 'dg2_diesel_consumed_lit',
        'dg1_fuel_efficiency_kwh_per_lit': 'dg1_fuel_efficiency_kwh_per_lit',
        'dg2_fuel_efficiency_kwh_per_lit': 'dg2_fuel_efficiency_kwh_per_lit',
        'overall_dg_fuel_efficiency': 'overall_dg_fuel_efficiency',
        'co2_dg1_tco2': 'co2_dg1_tco2',
        'co2_dg2_tco2': 'co2_dg2_tco2',
        'total_co2_from_dgs': 'total_co2_from_dgs'
    }
    actual_field = field_mapping.get(field_name, field_name)
    return float(getattr(obj, actual_field, 0) or 0)


field_mapping = {
    'dg1_diesel_level_pct': 'dg1_diesel_level_pct',
    'dg2_diesel_level_pct': 'dg2_diesel_level_pct',
    'dg1_diesel_refilled_ltr': 'dg1_diesel_refilled_ltr',
    'dg2_diesel_refilled_ltr': 'dg2_diesel_refilled_ltr',
    'dg1_total_runhours': 'dg1_total_runhours',
    'dg2_total_runhours': 'dg2_total_runhours',
    'dg1_daily_runhour_diesel_available_ltr': 'dg1_daily_runhour_diesel_available_ltr',
    'dg2_daily_runhour_diesel_available_ltr': 'dg2_daily_runhour_diesel_available_ltr',
    'dg1_kwh': 'dg1_kwh',
    'dg2_kwh': 'dg2_kwh',
    'total_energy_generated_by_dgs': 'total_energy_generated_by_dgs',
    'dg1_diesel_consumed_lit': 'dg1_diesel_consumed_lit',
    'dg2_diesel_consumed_lit': 'dg2_diesel_consumed_lit',
    'dg1_fuel_efficiency_kwh_per_lit': 'dg1_fuel_efficiency_kwh_per_lit',
    'dg2_fuel_efficiency_kwh_per_lit': 'dg2_fuel_efficiency_kwh_per_lit',
    'overall_dg_fuel_efficiency': 'overall_dg_fuel_efficiency',
    'co2_dg1_tco2': 'co2_dg1_tco2',
    'co2_dg2_tco2': 'co2_dg2_tco2',
    'total_co2_from_dgs': 'total_co2_from_dgs'
}
