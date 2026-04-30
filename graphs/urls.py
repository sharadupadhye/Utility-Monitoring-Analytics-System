from django.urls import path
from graphs.views.unit3.mseb_graphs_unit3 import mseb_graphs_unit3
from graphs.views.unit3.dg_graphs_unit3 import dg_graphs_unit3
from graphs.views.unit3.solar_graphs_unit3 import solar_graphs_unit3
from graphs.views.unit3.mseb_bill_graphs_unit3 import mseb_bill_graphs_unit3
from graphs.views.unit3.energy_fuel_graphs_unit3 import energy_fuel_graphs_unit3
from graphs.views.unit3.utility_hvac_electricity_graphs_unit3 import utility_hvac_electricity_graphs_unit3
from graphs.views.unit3.utility_run_hours_graphs_unit3 import utility_run_hours_graphs_unit3
from graphs.views.unit4.dg_graphs_unit4 import dg_graphs_unit4

app_name = 'graphs'

urlpatterns = [
    path('unit3/mseb/', mseb_graphs_unit3, name='mseb_graphs_unit3'),
    path('unit3/dg/', dg_graphs_unit3, name='dg_graphs_unit3'),
    path('unit3/solar/', solar_graphs_unit3, name='solar_graphs_unit3'),
    path('unit3/mseb-bill/', mseb_bill_graphs_unit3, name='mseb_bill_graphs_unit3'),
    path('unit3/energy-fuel/', energy_fuel_graphs_unit3, name='energy_fuel_graphs_unit3'),
    path('unit3/utility-hvac-electricity/', utility_hvac_electricity_graphs_unit3, name='utility_hvac_electricity_graphs_unit3'),
    path('unit3/utility-run-hours/', utility_run_hours_graphs_unit3, name='utility_run_hours_graphs_unit3'),
    path('unit4/dg/', dg_graphs_unit4, name='dg_graphs_unit4'),
]

