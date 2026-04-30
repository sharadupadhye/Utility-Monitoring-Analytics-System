from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.db.models import Sum, Avg, Count, F
from datetime import datetime, timedelta, date
from unit3_forms.models.models_unit3 import MSEBBillUnit3Model
import json
from decimal import Decimal


@require_http_methods(["GET", "POST"])
def mseb_bill_graphs_unit3(request):
    """
    View for displaying MSEB Bill unit-3 graphs with filters
    Graphs include:
    - Per unit cost
    - Recorded KWH
    - Recorded KVAH
    - PF
    - Contract Demand (kva)
    - Billed Demand (75% of CD) (kva)
    - Max Demand (kw)
    - Max Demand (kva)
    - Total Bill (with timely payment)
    - Per unit MSEB electricity cost (direct)
    - Per unit MSEB electricity cost (cumulative)
    - Demand Charges per KVA (Rs/-)
    - Levied Demand Charges (Rs/-)
    - Extra Demand Charges Paid due to higher CD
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
    selected_graph = request.GET.get('graph', 'per_unit_cost') or request.POST.get('graph', 'per_unit_cost')
    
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
    data = MSEBBillUnit3Model.objects.filter(
        date__range=[start_date, end_date]
    ).values('date').order_by('date')
    
    # Process data based on time period
    labels = []
    graph_data = {
        'per_unit_cost': [],
        'recorded_kwh': [],
        'recorded_kvah': [],
        'pf': [],
        'contract_demand_kva': [],
        'billed_demand_kva': [],
        'max_demand_kw': [],
        'max_demand_kva': [],
        'total_bill': [],
        'per_unit_mseb_cost_direct': [],
        'per_unit_mseb_cost_cumulative': [],
        'demand_charges_per_kva': [],
        'levied_demand_charges': [],
        'extra_demand_charges_paid': []
    }
    
    if time_period == 'day':
        # Daily data
        data = MSEBBillUnit3Model.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')
        
        for entry in data:
            labels.append(entry.date.strftime('%Y-%m-%d'))
            graph_data['per_unit_cost'].append(float(entry.per_unit_cost or 0))
            graph_data['recorded_kwh'].append(float(entry.recorded_kwh or 0))
            graph_data['recorded_kvah'].append(float(entry.recorded_kvah or 0))
            graph_data['pf'].append(float(entry.pf or 0))
            graph_data['contract_demand_kva'].append(float(entry.contract_demand_kva or 0))
            graph_data['billed_demand_kva'].append(float(entry.billed_demand_kva or 0))
            graph_data['max_demand_kw'].append(float(entry.max_demand_kw or 0))
            graph_data['max_demand_kva'].append(float(entry.max_demand_kva or 0))
            graph_data['total_bill'].append(float(entry.total_bill or 0))
            graph_data['per_unit_mseb_cost_direct'].append(float(entry.per_unit_mseb_cost_direct or 0))
            graph_data['per_unit_mseb_cost_cumulative'].append(float(entry.per_unit_mseb_cost_cumulative or 0))
            graph_data['demand_charges_per_kva'].append(float(entry.demand_charges_per_kva or 0))
            graph_data['levied_demand_charges'].append(float(entry.levied_demand_charges or 0))
            graph_data['extra_demand_charges_paid'].append(float(entry.extra_demand_charges_paid or 0))
    
    elif time_period == 'month':
        # Monthly aggregation
        data = MSEBBillUnit3Model.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'month': 'EXTRACT(MONTH FROM date)', 'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year', 'month').annotate(
            per_unit_cost=Avg('per_unit_cost'),
            recorded_kwh=Sum('recorded_kwh'),
            recorded_kvah=Sum('recorded_kvah'),
            pf=Avg('pf'),
            contract_demand_kva=Avg('contract_demand_kva'),
            billed_demand_kva=Avg('billed_demand_kva'),
            max_demand_kw=Avg('max_demand_kw'),
            max_demand_kva=Avg('max_demand_kva'),
            total_bill=Sum('total_bill'),
            per_unit_mseb_cost_direct=Avg('per_unit_mseb_cost_direct'),
            per_unit_mseb_cost_cumulative=Avg('per_unit_mseb_cost_cumulative'),
            demand_charges_per_kva=Avg('demand_charges_per_kva'),
            levied_demand_charges=Sum('levied_demand_charges'),
            extra_demand_charges_paid=Sum('extra_demand_charges_paid')
        ).order_by('year', 'month')
        
        for entry in data:
            labels.append(f"{int(entry['month'])}/{int(entry['year'])}")
            graph_data['per_unit_cost'].append(float(entry['per_unit_cost'] or 0))
            graph_data['recorded_kwh'].append(float(entry['recorded_kwh'] or 0))
            graph_data['recorded_kvah'].append(float(entry['recorded_kvah'] or 0))
            graph_data['pf'].append(float(entry['pf'] or 0))
            graph_data['contract_demand_kva'].append(float(entry['contract_demand_kva'] or 0))
            graph_data['billed_demand_kva'].append(float(entry['billed_demand_kva'] or 0))
            graph_data['max_demand_kw'].append(float(entry['max_demand_kw'] or 0))
            graph_data['max_demand_kva'].append(float(entry['max_demand_kva'] or 0))
            graph_data['total_bill'].append(float(entry['total_bill'] or 0))
            graph_data['per_unit_mseb_cost_direct'].append(float(entry['per_unit_mseb_cost_direct'] or 0))
            graph_data['per_unit_mseb_cost_cumulative'].append(float(entry['per_unit_mseb_cost_cumulative'] or 0))
            graph_data['demand_charges_per_kva'].append(float(entry['demand_charges_per_kva'] or 0))
            graph_data['levied_demand_charges'].append(float(entry['levied_demand_charges'] or 0))
            graph_data['extra_demand_charges_paid'].append(float(entry['extra_demand_charges_paid'] or 0))
    
    elif time_period in ['quarter-1', 'quarter-2', 'quarter-3', 'quarter-4']:
        # Quarterly view - individual quarters
        quarter_months = {
            'quarter-1': [4, 5, 6],      # Q1: Apr-Jun
            'quarter-2': [7, 8, 9],      # Q2: Jul-Sep
            'quarter-3': [10, 11, 12],   # Q3: Oct-Dec
            'quarter-4': [1, 2, 3]       # Q4: Jan-Mar
        }
        
        target_months = quarter_months[time_period]
        all_entries = MSEBBillUnit3Model.objects.filter(
            date__range=[start_date, end_date]
        ).order_by('date')
        
        # Filter entries by target quarter months
        quarters_by_year = {}
        for entry in all_entries:
            if entry.date.month in target_months:
                year = entry.date.year
                if year not in quarters_by_year:
                    quarters_by_year[year] = {
                        'per_unit_cost': [],
                        'recorded_kwh': [],
                        'recorded_kvah': [],
                        'pf': [],
                        'contract_demand_kva': [],
                        'billed_demand_kva': [],
                        'max_demand_kw': [],
                        'max_demand_kva': [],
                        'total_bill': [],
                        'per_unit_mseb_cost_direct': [],
                        'per_unit_mseb_cost_cumulative': [],
                        'demand_charges_per_kva': [],
                        'levied_demand_charges': [],
                        'extra_demand_charges_paid': []
                    }
                
                quarters_by_year[year]['per_unit_cost'].append(float(entry.per_unit_cost or 0))
                quarters_by_year[year]['recorded_kwh'].append(float(entry.recorded_kwh or 0))
                quarters_by_year[year]['recorded_kvah'].append(float(entry.recorded_kvah or 0))
                quarters_by_year[year]['pf'].append(float(entry.pf or 0))
                quarters_by_year[year]['contract_demand_kva'].append(float(entry.contract_demand_kva or 0))
                quarters_by_year[year]['billed_demand_kva'].append(float(entry.billed_demand_kva or 0))
                quarters_by_year[year]['max_demand_kw'].append(float(entry.max_demand_kw or 0))
                quarters_by_year[year]['max_demand_kva'].append(float(entry.max_demand_kva or 0))
                quarters_by_year[year]['total_bill'].append(float(entry.total_bill or 0))
                quarters_by_year[year]['per_unit_mseb_cost_direct'].append(float(entry.per_unit_mseb_cost_direct or 0))
                quarters_by_year[year]['per_unit_mseb_cost_cumulative'].append(float(entry.per_unit_mseb_cost_cumulative or 0))
                quarters_by_year[year]['demand_charges_per_kva'].append(float(entry.demand_charges_per_kva or 0))
                quarters_by_year[year]['levied_demand_charges'].append(float(entry.levied_demand_charges or 0))
                quarters_by_year[year]['extra_demand_charges_paid'].append(float(entry.extra_demand_charges_paid or 0))
        
        # Aggregate by year
        for year in sorted(quarters_by_year.keys()):
            labels.append(f"{time_period.replace('quarter-', 'Q')} {year}")
            graph_data['per_unit_cost'].append(float(sum(quarters_by_year[year]['per_unit_cost']) / len(quarters_by_year[year]['per_unit_cost']) if quarters_by_year[year]['per_unit_cost'] else 0))
            graph_data['recorded_kwh'].append(float(sum(quarters_by_year[year]['recorded_kwh'])))
            graph_data['recorded_kvah'].append(float(sum(quarters_by_year[year]['recorded_kvah'])))
            graph_data['pf'].append(float(sum(quarters_by_year[year]['pf']) / len(quarters_by_year[year]['pf']) if quarters_by_year[year]['pf'] else 0))
            graph_data['contract_demand_kva'].append(float(sum(quarters_by_year[year]['contract_demand_kva']) / len(quarters_by_year[year]['contract_demand_kva']) if quarters_by_year[year]['contract_demand_kva'] else 0))
            graph_data['billed_demand_kva'].append(float(sum(quarters_by_year[year]['billed_demand_kva']) / len(quarters_by_year[year]['billed_demand_kva']) if quarters_by_year[year]['billed_demand_kva'] else 0))
            graph_data['max_demand_kw'].append(float(sum(quarters_by_year[year]['max_demand_kw']) / len(quarters_by_year[year]['max_demand_kw']) if quarters_by_year[year]['max_demand_kw'] else 0))
            graph_data['max_demand_kva'].append(float(sum(quarters_by_year[year]['max_demand_kva']) / len(quarters_by_year[year]['max_demand_kva']) if quarters_by_year[year]['max_demand_kva'] else 0))
            graph_data['total_bill'].append(float(sum(quarters_by_year[year]['total_bill'])))
            graph_data['per_unit_mseb_cost_direct'].append(float(sum(quarters_by_year[year]['per_unit_mseb_cost_direct']) / len(quarters_by_year[year]['per_unit_mseb_cost_direct']) if quarters_by_year[year]['per_unit_mseb_cost_direct'] else 0))
            graph_data['per_unit_mseb_cost_cumulative'].append(float(sum(quarters_by_year[year]['per_unit_mseb_cost_cumulative']) / len(quarters_by_year[year]['per_unit_mseb_cost_cumulative']) if quarters_by_year[year]['per_unit_mseb_cost_cumulative'] else 0))
            graph_data['demand_charges_per_kva'].append(float(sum(quarters_by_year[year]['demand_charges_per_kva']) / len(quarters_by_year[year]['demand_charges_per_kva']) if quarters_by_year[year]['demand_charges_per_kva'] else 0))
            graph_data['levied_demand_charges'].append(float(sum(quarters_by_year[year]['levied_demand_charges'])))
            graph_data['extra_demand_charges_paid'].append(float(sum(quarters_by_year[year]['extra_demand_charges_paid'])))
    
    elif time_period == 'year':
        # Yearly aggregation
        data = MSEBBillUnit3Model.objects.filter(
            date__range=[start_date, end_date]
        ).extra(
            select={'year': 'EXTRACT(YEAR FROM date)'}
        ).values('year').annotate(
            per_unit_cost=Avg('per_unit_cost'),
            recorded_kwh=Sum('recorded_kwh'),
            recorded_kvah=Sum('recorded_kvah'),
            pf=Avg('pf'),
            contract_demand_kva=Avg('contract_demand_kva'),
            billed_demand_kva=Avg('billed_demand_kva'),
            max_demand_kw=Avg('max_demand_kw'),
            max_demand_kva=Avg('max_demand_kva'),
            total_bill=Sum('total_bill'),
            per_unit_mseb_cost_direct=Avg('per_unit_mseb_cost_direct'),
            per_unit_mseb_cost_cumulative=Avg('per_unit_mseb_cost_cumulative'),
            demand_charges_per_kva=Avg('demand_charges_per_kva'),
            levied_demand_charges=Sum('levied_demand_charges'),
            extra_demand_charges_paid=Sum('extra_demand_charges_paid')
        ).order_by('year')
        
        for entry in data:
            labels.append(str(int(entry['year'])))
            graph_data['per_unit_cost'].append(float(entry['per_unit_cost'] or 0))
            graph_data['recorded_kwh'].append(float(entry['recorded_kwh'] or 0))
            graph_data['recorded_kvah'].append(float(entry['recorded_kvah'] or 0))
            graph_data['pf'].append(float(entry['pf'] or 0))
            graph_data['contract_demand_kva'].append(float(entry['contract_demand_kva'] or 0))
            graph_data['billed_demand_kva'].append(float(entry['billed_demand_kva'] or 0))
            graph_data['max_demand_kw'].append(float(entry['max_demand_kw'] or 0))
            graph_data['max_demand_kva'].append(float(entry['max_demand_kva'] or 0))
            graph_data['total_bill'].append(float(entry['total_bill'] or 0))
            graph_data['per_unit_mseb_cost_direct'].append(float(entry['per_unit_mseb_cost_direct'] or 0))
            graph_data['per_unit_mseb_cost_cumulative'].append(float(entry['per_unit_mseb_cost_cumulative'] or 0))
            graph_data['demand_charges_per_kva'].append(float(entry['demand_charges_per_kva'] or 0))
            graph_data['levied_demand_charges'].append(float(entry['levied_demand_charges'] or 0))
            graph_data['extra_demand_charges_paid'].append(float(entry['extra_demand_charges_paid'] or 0))
    
    # Get current selected graph data
    current_graph_data = graph_data.get(selected_graph, [])
    
    # Graph configurations
    graph_configs = {
        'per_unit_cost': {
            'title': 'Per Unit Cost',
            'label': 'Rs/kWh',
            'color': '#0b5ed7'
        },
        'recorded_kwh': {
            'title': 'Recorded KWH',
            'label': 'kWh',
            'color': '#084db0'
        },
        'recorded_kvah': {
            'title': 'Recorded KVAH',
            'label': 'kVAh',
            'color': '#0641a0'
        },
        'pf': {
            'title': 'Power Factor (PF)',
            'label': 'PF',
            'color': '#043c8c'
        },
        'contract_demand_kva': {
            'title': 'Contract Demand',
            'label': 'kVA',
            'color': '#023778'
        },
        'billed_demand_kva': {
            'title': 'Billed Demand (75% of CD)',
            'label': 'kVA',
            'color': '#003064'
        },
        'max_demand_kw': {
            'title': 'Max Demand',
            'label': 'kW',
            'color': '#002350'
        },
        'max_demand_kva': {
            'title': 'Max Demand',
            'label': 'kVA',
            'color': '#001a3c'
        },
        'total_bill': {
            'title': 'Total Bill (with timely payment)',
            'label': 'Rs',
            'color': '#001028'
        },
        'per_unit_mseb_cost_direct': {
            'title': 'Per Unit MSEB Electricity Cost (Direct)',
            'label': 'Rs/kWh',
            'color': '#000814'
        },
        'per_unit_mseb_cost_cumulative': {
            'title': 'Per Unit MSEB Electricity Cost (Cumulative)',
            'label': 'Rs/kWh',
            'color': '#000000'
        },
        'demand_charges_per_kva': {
            'title': 'Demand Charges per KVA',
            'label': 'Rs/kVA',
            'color': '#1a1a1a'
        },
        'levied_demand_charges': {
            'title': 'Levied Demand Charges',
            'label': 'Rs',
            'color': '#333333'
        },
        'extra_demand_charges_paid': {
            'title': 'Extra Demand Charges Paid due to higher CD',
            'label': 'Rs',
            'color': '#4d4d4d'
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
    
    return render(request, 'unit3/mseb_bill_graphs_unit3.html', context)


def _get_available_entries(request):
    """Fetch available entries for comparison based on type"""
    comparison_type = request.POST.get('comparison_type')
    entries = []
    
    if comparison_type == 'day':
        # Get all unique dates from database
        dates = MSEBBillUnit3Model.objects.values_list('date', flat=True).distinct().order_by('-date')
        entries = [{'value': str(d), 'label': d.strftime('%A, %B %d, %Y')} for d in dates]
        
    elif comparison_type == 'week':
        # Get weeks (ISO week numbers with year)
        from datetime import datetime
        all_entries = MSEBBillUnit3Model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = MSEBBillUnit3Model.objects.all().order_by('-date').values_list('date', flat=True)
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
        all_entries = MSEBBillUnit3Model.objects.all().order_by('-date').values_list('date', flat=True)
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
        years = MSEBBillUnit3Model.objects.extra(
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
            'per_unit_cost': 'Per Unit Cost',
            'recorded_kwh': 'Recorded KWH',
            'recorded_kvah': 'Recorded KVAH',
            'pf': 'Power Factor (PF)',
            'contract_demand_kva': 'Contract Demand (kVA)',
            'billed_demand_kva': 'Billed Demand (75% of CD) (kVA)',
            'max_demand_kw': 'Max Demand (kW)',
            'max_demand_kva': 'Max Demand (kVA)',
            'total_bill': 'Total Bill (with timely payment)',
            'per_unit_mseb_cost_direct': 'Per Unit MSEB Electricity Cost (Direct)',
            'per_unit_mseb_cost_cumulative': 'Per Unit MSEB Electricity Cost (Cumulative)',
            'demand_charges_per_kva': 'Demand Charges per KVA (Rs/-)',
            'levied_demand_charges': 'Levied Demand Charges (Rs/-)',
            'extra_demand_charges_paid': 'Extra Demand Charges Paid due to higher CD'
        }
        
        for entry_idx, entry in enumerate(comparison_entries):
            entry_type = entry['type']
            entry_value = str(entry['value'])  # Ensure value is a string
            label = entry['label']
            graph_type = entry.get('graph', 'per_unit_cost')
            graph_label = entry.get('graphLabel', graph_labels.get(graph_type, 'Unknown'))
            
            data_value = 0
            
            if entry_type == 'day':
                try:
                    day_date = datetime.strptime(entry_value, '%Y-%m-%d').date()
                except (ValueError, AttributeError) as e:
                    continue
                    
                day_data = MSEBBillUnit3Model.objects.filter(date=day_date).first()
                if day_data:
                    data_value = float(_get_field_value(day_data, graph_type))
                    
            elif entry_type == 'week':
                try:
                    iso_year, iso_week = map(int, entry_value.split('-W'))
                except (ValueError, AttributeError) as e:
                    continue
                    
                week_start = datetime.strptime(f"{iso_year}-W{iso_week:02d}-1", "%Y-W%W-%w").date()
                week_end = week_start + timedelta(days=6)
                
                week_entries = MSEBBillUnit3Model.objects.filter(
                    date__range=[week_start, week_end]
                )

                if graph_type in ['per_unit_cost', 'pf', 'contract_demand_kva', 'billed_demand_kva', 'max_demand_kw', 'max_demand_kva', 'per_unit_mseb_cost_direct', 'per_unit_mseb_cost_cumulative', 'demand_charges_per_kva']:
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
                
                month_entries = MSEBBillUnit3Model.objects.filter(
                    date__range=[month_start, month_end]
                )
                
                if graph_type in ['per_unit_cost', 'pf', 'contract_demand_kva', 'billed_demand_kva', 'max_demand_kw', 'max_demand_kva', 'per_unit_mseb_cost_direct', 'per_unit_mseb_cost_cumulative', 'demand_charges_per_kva']:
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
                quarter_data = MSEBBillUnit3Model.objects.filter(
                    date__year=year if quarter in [1, 2, 3] else year,
                    date__month__in=target_months
                )
                
                if graph_type in ['per_unit_cost', 'pf', 'contract_demand_kva', 'billed_demand_kva', 'max_demand_kw', 'max_demand_kva', 'per_unit_mseb_cost_direct', 'per_unit_mseb_cost_cumulative', 'demand_charges_per_kva']:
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
                    
                year_data = MSEBBillUnit3Model.objects.filter(date__year=year)
                
                if graph_type in ['per_unit_cost', 'pf', 'contract_demand_kva', 'billed_demand_kva', 'max_demand_kw', 'max_demand_kva', 'per_unit_mseb_cost_direct', 'per_unit_mseb_cost_cumulative', 'demand_charges_per_kva']:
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
        'per_unit_cost': 'per_unit_cost',
        'recorded_kwh': 'recorded_kwh',
        'recorded_kvah': 'recorded_kvah',
        'pf': 'pf',
        'contract_demand_kva': 'contract_demand_kva',
        'billed_demand_kva': 'billed_demand_kva',
        'max_demand_kw': 'max_demand_kw',
        'max_demand_kva': 'max_demand_kva',
        'total_bill': 'total_bill',
        'per_unit_mseb_cost_direct': 'per_unit_mseb_cost_direct',
        'per_unit_mseb_cost_cumulative': 'per_unit_mseb_cost_cumulative',
        'demand_charges_per_kva': 'demand_charges_per_kva',
        'levied_demand_charges': 'levied_demand_charges',
        'extra_demand_charges_paid': 'extra_demand_charges_paid'
    }
    
    actual_field = field_mapping.get(field_name, field_name)
    return float(getattr(obj, actual_field, 0) or 0)


def _get_aggregated_field(field_name):
    """Get the appropriate aggregation function for a field"""
    field_mapping = {
        'per_unit_cost': 'per_unit_cost',
        'recorded_kwh': 'recorded_kwh',
        'recorded_kvah': 'recorded_kvah',
        'pf': 'pf',
        'contract_demand_kva': 'contract_demand_kva',
        'billed_demand_kva': 'billed_demand_kva',
        'max_demand_kw': 'max_demand_kw',
        'max_demand_kva': 'max_demand_kva',
        'total_bill': 'total_bill',
        'per_unit_mseb_cost_direct': 'per_unit_mseb_cost_direct',
        'per_unit_mseb_cost_cumulative': 'per_unit_mseb_cost_cumulative',
        'demand_charges_per_kva': 'demand_charges_per_kva',
        'levied_demand_charges': 'levied_demand_charges',
        'extra_demand_charges_paid': 'extra_demand_charges_paid'
    }
    
    actual_field = field_mapping.get(field_name, field_name)
    if field_name in ['per_unit_cost', 'pf', 'contract_demand_kva', 'billed_demand_kva', 'max_demand_kw', 'max_demand_kva', 'per_unit_mseb_cost_direct', 'per_unit_mseb_cost_cumulative', 'demand_charges_per_kva']:
        return Avg(actual_field)
    else:
        return Sum(actual_field)


# Field mapping for aggregations
field_mapping = {
    'per_unit_cost': 'per_unit_cost',
    'recorded_kwh': 'recorded_kwh',
    'recorded_kvah': 'recorded_kvah',
    'pf': 'pf',
    'contract_demand_kva': 'contract_demand_kva',
    'billed_demand_kva': 'billed_demand_kva',
    'max_demand_kw': 'max_demand_kw',
    'max_demand_kva': 'max_demand_kva',
    'total_bill': 'total_bill',
    'per_unit_mseb_cost_direct': 'per_unit_mseb_cost_direct',
    'per_unit_mseb_cost_cumulative': 'per_unit_mseb_cost_cumulative',
    'demand_charges_per_kva': 'demand_charges_per_kva',
    'levied_demand_charges': 'levied_demand_charges',
    'extra_demand_charges_paid': 'extra_demand_charges_paid'
}