"""
URL configuration for utility_data project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from unit3_forms.views.unit3 import main_views
from unit3_forms.views.unit3 import mseb_unit3_views
from unit3_forms.views.unit3 import dg_unit3_views
from unit3_forms.views.unit3 import solar_unit3_views
from unit3_forms.views.unit3 import oldReference_views
from unit3_forms.views.unit3 import utility_hvac_electricity_unit3_views
from unit3_forms.views.unit3 import energy_fuel_unit3_views
from unit3_forms.views.unit3 import mseb_bill_unit3_views
from unit3_forms.views.unit4 import mseb_unit4_views, dg_unit4_views
from unit3_forms.views.unit3 import utlity_run_hours_unit3_views
from unit3_forms.views.unit3 import report_views
from unit3_forms.views.unit3 import export_views


 

urlpatterns = [
    path('', main_views.home, name='home'),
    path('report/', report_views.report, name='report'),
    path('report/api/get-data/', report_views.get_report_data, name='report_get_data'),
    path('report/api/get-settings/', report_views.get_report_settings, name='report_get_settings'),
    path('report/api/get-years/', report_views.get_available_years, name='report_get_years'),
    path('report/api/save-unit-cost/', report_views.save_unit_cost, name='report_save_unit_cost'),
    path('report/api/save-quarter-dates/', report_views.save_quarter_dates, name='report_save_quarter_dates'),
    path('report/export/', export_views.report_export, name='report_export'),

    # old refernce page
    path('old_reference/', oldReference_views.old_reference, name='old_reference'),
    path('unit4/', mseb_unit4_views.unit4, name='unit4'),
    path('mseb_unit4/p1/', mseb_unit4_views.u4_mseb_p1, name='mseb_unit4'),
    path('u4_mseb_dg/p1/save-row/', mseb_unit4_views.u4_mseb_p1_save_row, name='u4_mseb_p1_save_row'),
    path('u4_mseb_dg/p1/delete-row/', mseb_unit4_views.u4_mseb_p1_delete_row, name='u4_mseb_p1_delete_row'),
    path('u4_mseb_dg/p1/bulk-save/', mseb_unit4_views.u4_mseb_p1_bulk_save, name='u4_mseb_p1_bulk_save'),
    path('u4_mseb_dg/p1/validate-rows/', mseb_unit4_views.u4_mseb_p1_validate_rows, name='u4_mseb_p1_validate_rows'),
    path('u3_mseb_dg/save-row/', oldReference_views.u3_mseb_dg_save_row, name='u3_mseb_dg_save_row'),
    path('u3_mseb_dg/delete-row/', oldReference_views.u3_mseb_dg_delete_row, name='u3_mseb_dg_delete_row'),
    path('u3_mseb_dg/bulk-save/', oldReference_views.u3_mseb_dg_bulk_save, name='u3_mseb_dg_bulk_save'),

    # mseb
    path('mseb_unit3/p1/', mseb_unit3_views.u3_mseb_p1, name='mseb_unit3'),
    path('u3_mseb_dg/p1/save-row/', mseb_unit3_views.u3_mseb_p1_save_row, name='u3_mseb_p1_save_row'),
    path('u3_mseb_dg/p1/delete-row/', mseb_unit3_views.u3_mseb_p1_delete_row, name='u3_mseb_p1_delete_row'),
    path('u3_mseb_dg/p1/bulk-save/', mseb_unit3_views.u3_mseb_p1_bulk_save, name='u3_mseb_p1_bulk_save'),
    path('u3_mseb_dg/p1/validate-rows/', mseb_unit3_views.u3_mseb_p1_validate_rows, name='u3_mseb_p1_validate_rows'),
    path('u3_mseb_dg/p1/get-entries/', mseb_unit3_views.u3_mseb_p1_get_entries, name='u3_mseb_p1_get_entries'),
 
    #  DG
    path('dg_unit3/p2/', dg_unit3_views.u3_mseb_p2, name='dg_unit3'),
    path('u3_dg/p2/save-row/', dg_unit3_views.dg_unit3_save_row, name='dg_unit3_save_row'),
    path('u3_dg/p2/delete-row/', dg_unit3_views.dg_unit3_delete_row, name='dg_unit3_delete_row'),
    path('u3_dg/p2/bulk-save/', dg_unit3_views.dg_unit3_bulk_save, name='dg_unit3_bulk_save'),
    path('u3_dg/p2/validate-rows/', dg_unit3_views.dg_unit3_validate_rows, name='dg_unit3_validate_rows'),

    path('dg_unit4/p2/', dg_unit4_views.u4_dg_p2, name='dg_unit4'),
    path('u4_dg/p2/save-row/', dg_unit4_views.dg_unit4_save_row, name='dg_unit4_save_row'),
    path('u4_dg/p2/delete-row/', dg_unit4_views.dg_unit4_delete_row, name='dg_unit4_delete_row'),
    path('u4_dg/p2/bulk-save/', dg_unit4_views.dg_unit4_bulk_save, name='dg_unit4_bulk_save'),
    path('u4_dg/p2/validate-rows/', dg_unit4_views.dg_unit4_validate_rows, name='dg_unit4_validate_rows'),
   

    # Solar
    path('solar_unit3/p3/', solar_unit3_views.u3_mseb_p3, name='solar_unit3'),
    path('u3_solar/p3/save-row/', solar_unit3_views.solar_unit3_save_row, name='solar_unit3_save_row'),
    path('u3_solar/p3/delete-row/', solar_unit3_views.solar_unit3_delete_row, name='solar_unit3_delete_row'),
    path('u3_solar/p3/bulk-save/', solar_unit3_views.solar_unit3_bulk_save, name='solar_unit3_bulk_save'),
    path('u3_solar/p3/validate-rows/', solar_unit3_views.solar_unit3_validate_rows, name='solar_unit3_validate_rows'),
    
    
    path('mseb_bill_unit3/p1/', mseb_bill_unit3_views.mseb_bill_unit3, name='mseb_bill_unit3'),
    path('u3_mseb_bill/p1/save-row/', mseb_bill_unit3_views.mseb_bill_unit3_save_row, name='mseb_bill_unit3_save_row'),
    path('u3_mseb_bill/p1/delete-row/', mseb_bill_unit3_views.mseb_bill_unit3_delete_row, name='mseb_bill_unit3_delete_row'),
    path('u3_mseb_bill/p1/bulk-save/', mseb_bill_unit3_views.mseb_bill_unit3_bulk_save, name='mseb_bill_unit3_bulk_save'),
    path('u3_mseb_bill/p1/validate-rows/', mseb_bill_unit3_views.mseb_bill_unit3_validate_rows, name='mseb_bill_unit3_validate_rows'),
   
    path('energy_fuel_unit3/p1/', energy_fuel_unit3_views.energy_fuel_unit3, name='energy_fuel_unit3'),
    path('u3_energy_fuel/p1/save-row/', energy_fuel_unit3_views.energy_fuel_unit3_save_row, name='energy_fuel_unit3_save_row'),
    path('u3_energy_fuel/p1/delete-row/', energy_fuel_unit3_views.energy_fuel_unit3_delete_row, name='energy_fuel_unit3_delete_row'),
    path('u3_energy_fuel/p1/bulk-save/', energy_fuel_unit3_views.energy_fuel_unit3_bulk_save, name='energy_fuel_unit3_bulk_save'),
    path('u3_energy_fuel/p1/validate-rows/', energy_fuel_unit3_views.energy_fuel_unit3_validate_rows, name='energy_fuel_unit3_validate_rows'),
    path('u3_energy_fuel/p1/get-mseb-data/', energy_fuel_unit3_views.energy_fuel_unit3_get_mseb_data, name='energy_fuel_unit3_get_mseb_data'),
    path('u3_energy_fuel/p1/get-dg-data/', energy_fuel_unit3_views.energy_fuel_unit3_get_dg_data, name='energy_fuel_unit3_get_dg_data'),
    path('u3_energy_fuel/p1/get-solar-data/', energy_fuel_unit3_views.energy_fuel_unit3_get_solar_data, name='energy_fuel_unit3_get_solar_data'),
    
    path('utlity_hvac_electricity_unit3/p1/', utility_hvac_electricity_unit3_views.utility_hvac_electricity_unit3, name='utility_hvac_electricity_unit3'),
    path('u3_utility_hvac/p1/save-row/', utility_hvac_electricity_unit3_views.utility_hvac_electricity_unit3_save_row, name='utility_hvac_electricity_unit3_save_row'),
    path('u3_utility_hvac/p1/delete-row/', utility_hvac_electricity_unit3_views.utility_hvac_electricity_unit3_delete_row, name='utility_hvac_electricity_unit3_delete_row'),
    path('u3_utility_hvac/p1/bulk-save/', utility_hvac_electricity_unit3_views.utility_hvac_electricity_unit3_bulk_save, name='utility_hvac_electricity_unit3_bulk_save'),
    path('u3_utility_hvac/p1/validate-rows/', utility_hvac_electricity_unit3_views.utility_hvac_electricity_unit3_validate_rows, name='utility_hvac_electricity_unit3_validate_rows'),
    
    path('utility_run_hours_unit3/p1/', utlity_run_hours_unit3_views.utlity_run_hours_unit3, name='utility_run_hours_unit3'),
    path('u3_utility_run_hours/p1/save-row/', utlity_run_hours_unit3_views.utility_run_hours_unit3_save_row, name='utility_run_hours_unit3_save_row'),
    path('u3_utility_run_hours/p1/delete-row/', utlity_run_hours_unit3_views.utility_run_hours_unit3_delete_row, name='utility_run_hours_unit3_delete_row'),
    path('u3_utility_run_hours/p1/bulk-save/', utlity_run_hours_unit3_views.utility_run_hours_unit3_bulk_save, name='utility_run_hours_unit3_bulk_save'),
    path('u3_utility_run_hours/p1/validate-rows/', utlity_run_hours_unit3_views.utility_run_hours_unit3_validate_rows, name='utility_run_hours_unit3_validate_rows'),    path('u3_utility_run_hours/p1/get-dg-data/', utlity_run_hours_unit3_views.utlity_run_hours_unit3_get_dg_data, name='utlity_run_hours_unit3_get_dg_data'),    
    

 

]

