from django.db import models
from django.core.exceptions import ValidationError

class MSEBDGEntry(models.Model):
    # Basic Info
    date = models.DateField()
    financial_year = models.CharField(max_length=20)
    
    factory_status_choices = [
        ('working', 'Working'),
        ('weekoff', 'Week Off'),
        ('holiday', 'Holiday'),
        ('production_off', 'Production On:Staff Off'),
        ('production_on', 'Production Off:Staff On'),
    ]
    factory_status = models.CharField(max_length=30, choices=factory_status_choices)
    
    area_choices = [
        ('chiller', 'Chiller'),
        ('production', 'Production'),
        ('ahu_1', 'AHU-1:CRD350'),
        ('ahu_2', 'AHU-2:CRD300'),
        ('ahu_3', 'AHU-3:CRD400'),
    ]
    area = models.CharField(max_length=20, choices=area_choices)

    # Power Readings / Production
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    hours = models.TimeField(null=True, blank=True)

    # DG Runtime (all numeric)
    comp1_start = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    comp2_start = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    comp1_end = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    comp2_end = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    comp1_total = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    comp2_total = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Water / Temp
    water_temp = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    # Additional
    remarks = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.date} - {self.area} - {self.factory_status}"




# Create your models here.
from django.db import models

class MSEBDGLog(models.Model):
    # Basic Info
    date = models.DateField()
    financial_year = models.CharField(max_length=20)  # e.g., "2025-26"
    
    factory_status_choices = [
        ('working', 'Working'),
        ('weekoff', 'Week Off'),
        ('holiday', 'Holiday'),
        ('production_off', 'Production On:Staff Off'),
        ('production_on', 'Production Off:Staff On'),
    ]
    factory_status = models.CharField(max_length=30, choices=factory_status_choices)

    # Power Readings
    kvah_mseb_morning = models.PositiveIntegerField(null=True, blank=True)
    kvah_recorded = models.PositiveIntegerField(null=True, blank=True)
    kwh_mseb_morning = models.PositiveIntegerField(null=True, blank=True)
    kwh_recorded = models.PositiveIntegerField(null=True, blank=True)

    # MSEB Power Failure
    pf_calculated = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    no_of_mseb_power_fails_morning = models.PositiveIntegerField(null=True, blank=True)
    # CO2 emissions factor for grid consumption (tCO2/MWh)
    co2_from_grid_tco2_mwh = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)

    # DG Runtime
    dg01_hr = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    dg02_hr = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
   

    # DG Meter Readings
    dg1_reading = models.PositiveIntegerField(null=True, blank=True)
    dg1_units = models.PositiveIntegerField(null=True, blank=True)
    dg2_reading = models.PositiveIntegerField(null=True, blank=True)
    dg2_units = models.PositiveIntegerField(null=True, blank=True)
    dg_gen_electricity = models.PositiveIntegerField(null=True, blank=True)

    # DG Diesel
    dg1_diesel_used = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    dg2_diesel_used = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    dg01_refilled = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    dg02_refilled = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    emergency_tank = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    total_refilled = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    fire_hydrant_pump = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    diesel_refilled = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    # Additional Info
    remark = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.date} - {self.factory_status}"


class MSEBDGPage1Entry(models.Model):
    # Basic Info
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    # Page1: KVAH/KWH + MSEB failure info
    kvah_mseb_morning = models.PositiveIntegerField(null=True, blank=True)
    kvah_recorded = models.PositiveIntegerField(null=True, blank=True)

    kwh_mseb_morning = models.PositiveIntegerField(null=True, blank=True)
    kwh_recorded = models.PositiveIntegerField(null=True, blank=True)

    pf_calculated = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    no_of_mseb_power_fails_morning = models.PositiveIntegerField(null=True, blank=True)
    mseb_total_power_failure_time = models.PositiveIntegerField(null=True, blank=True)
    co2_from_grid_tco2_mwh = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)

    remark = models.TextField(blank=True, null=True)
  

    def save(self, *args, **kwargs):
        # No auto computation - values are set from UI payload
        super().save(*args, **kwargs)

    def __str__(self):
        return f"P1 {self.date} - {self.factory_status}"
    class Meta:
        verbose_name = "MSEB Runtime"
        verbose_name_plural = "MSEB Runtimes"


class MSEBDGPage2Entry(models.Model):
    # Basic Info
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    # Page2: DG Meter Readings (repeat) + DG Diesel
    dg1_reading = models.PositiveIntegerField(null=True, blank=True)
    dg1_units = models.PositiveIntegerField(null=True, blank=True)
    dg2_reading = models.PositiveIntegerField(null=True, blank=True)
    dg2_units = models.PositiveIntegerField(null=True, blank=True)
    dg_gen_electricity = models.PositiveIntegerField(null=True, blank=True)

    dg1_diesel_used = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    dg2_diesel_used = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    dg01_refilled = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    dg02_refilled = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    emergency_tank = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    total_refilled = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    fire_hydrant_pump = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    diesel_refilled = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"P2 {self.date} - {self.factory_status}"
    class Meta:
        verbose_name = "DG Runtime"
        verbose_name_plural = "DG Runtimes"


class DG_unit3_model(models.Model):
    """Combined DG page model for unit3 as requested by user.

    Stores manual columns and computes derived columns on save.
    """
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    # Manual inputs
    dg1_total_runhours = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg2_total_runhours = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    dg1_diesel_till_date = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg2_diesel_till_date = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    dg1_diesel_level_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    dg2_diesel_level_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    dg1_diesel_refilled_ltr = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg2_diesel_refilled_ltr = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Diesel available for daily runhours (new columns in template)
    dg1_daily_runhour_diesel_available_ltr = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    dg2_daily_runhour_diesel_available_ltr = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)

    # Derived fields (computed on save)
    dg1_approx_diesel_consumed_ltr = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    dg2_approx_diesel_consumed_ltr = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)

    dg1_kwh = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    dg2_kwh = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    total_energy_generated_by_dgs = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)

    dg1_diesel_consumed_lit = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    dg2_diesel_consumed_lit = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)

    dg1_fuel_efficiency_kwh_per_lit = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    dg2_fuel_efficiency_kwh_per_lit = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    overall_dg_fuel_efficiency = models.DecimalField(max_digits=12, decimal_places=6, null=True, blank=True)

    co2_dg1_tco2 = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    co2_dg2_tco2 = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    total_co2_from_dgs = models.DecimalField(max_digits=12, decimal_places=6, null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def compute_derived(self):
        # No automatic derived computation in model. Values are saved directly from request payload.
        return

    def save(self, *args, **kwargs):
        # We keep the method for compatibility but do not auto-compute.
        super().save(*args, **kwargs)


class UtilityHVAC_unit3_model(models.Model):
    """Utility HVAC electricity table for unit3. Mirrors DG page behavior but with panel readings.

    Stores meter readings for MSEB, DG, Sub-LT Panel, UPS Panel, HVAC Panel, AHU-01..03 and Chiller Panel.
    """
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    # Manual meter readings (cumulative)
    mseb_reading = models.PositiveIntegerField(null=True, blank=True)
    dg_reading = models.PositiveIntegerField(null=True, blank=True)
    sub_lt_panel_reading = models.PositiveIntegerField(null=True, blank=True)
    ups_panel_reading = models.PositiveIntegerField(null=True, blank=True)
    hvac_panel_reading = models.PositiveIntegerField(null=True, blank=True)
    ahu_01_reading = models.PositiveIntegerField(null=True, blank=True)
    ahu_02_reading = models.PositiveIntegerField(null=True, blank=True)
    ahu_03_reading = models.PositiveIntegerField(null=True, blank=True)
    chiller_panel_reading = models.PositiveIntegerField(null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    def __str__(self):
        return f"UHAVC {self.date} - {self.factory_status}"

    class Meta:
        verbose_name = 'Utility HVAC Unit3 Entry'
        verbose_name_plural = 'Utility HVAC Unit3 Entries'


class Solar_unit3_model(models.Model):
    """Solar Unit3 entries: stores daily solar generation metrics for unit3.

    Mirrors the DG page structure but with solar-specific numeric fields.
    """
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    generation_status = models.CharField(max_length=40, blank=True)
    solar_electricity_generated_kwh = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    solar_specific_yield = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    expected_solar_generation_kwh = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    solar_generation_yield_pct = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)
    co2_emissions_prevented_tco2_mwh = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    remark = models.TextField(blank=True, null=True)

    def compute_derived(self):
        from decimal import Decimal, ROUND_HALF_UP
        try:
            if self.solar_electricity_generated_kwh is not None and self.expected_solar_generation_kwh not in (None, 0):
                self.solar_generation_yield_pct = (Decimal(self.solar_electricity_generated_kwh) / Decimal(self.expected_solar_generation_kwh) * Decimal('100')).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
            else:
                self.solar_generation_yield_pct = None
        except Exception:
            self.solar_generation_yield_pct = None
        
        try:
            if self.solar_electricity_generated_kwh is not None:
                self.co2_emissions_prevented_tco2_mwh = (Decimal(self.solar_electricity_generated_kwh) / Decimal('1000') * Decimal('0.727')).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
            else:
                self.co2_emissions_prevented_tco2_mwh = None
        except Exception:
            self.co2_emissions_prevented_tco2_mwh = None

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Solar3 {self.date} - {self.factory_status}"


class EnergyFuel_unit3_model(models.Model):
    """Energy & Fuel combined page for Unit 3.

    Stores manual inputs and computes derived totals/costs on save.
    """
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    # Manual inputs
    grid_electricity_kwh = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    dg_generated_kwh = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    solar_generated_kwh = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)

    diesel_cost_per_ltr = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    grid_per_kwh_cost_cumulative = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)

    # Optional: DG fuel efficiency provided or computed elsewhere
    dg_fuel_efficiency_kwh_per_ltr = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)

    # Derived fields (computed)
    total_grid_plus_dg_kwh = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    total_grid_dg_solar_kwh = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    total_cost_grid_mseb = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    cost_per_kwh_dg = models.DecimalField(max_digits=12, decimal_places=6, null=True, blank=True)
    cost_per_kwh_solar = models.DecimalField(max_digits=12, decimal_places=6, null=True, blank=True)
    cost_savings_from_solar = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def compute_derived(self):
        from decimal import Decimal, ROUND_HALF_UP
        try:
            if self.grid_electricity_kwh is not None and self.dg_generated_kwh is not None:
                self.total_grid_plus_dg_kwh = (Decimal(self.grid_electricity_kwh) + Decimal(self.dg_generated_kwh)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
            else:
                self.total_grid_plus_dg_kwh = None

            if self.total_grid_plus_dg_kwh is not None and self.solar_generated_kwh is not None:
                self.total_grid_dg_solar_kwh = (Decimal(self.total_grid_plus_dg_kwh) + Decimal(self.solar_generated_kwh)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
            else:
                self.total_grid_dg_solar_kwh = None

            if self.grid_electricity_kwh is not None and self.grid_per_kwh_cost_cumulative is not None:
                self.total_cost_grid_mseb = (Decimal(self.grid_electricity_kwh) * Decimal(self.grid_per_kwh_cost_cumulative)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
            else:
                self.total_cost_grid_mseb = None

            if self.dg_generated_kwh is not None and self.dg_fuel_efficiency_kwh_per_ltr is not None and self.diesel_cost_per_ltr is not None:
                # Cost of Electricity generated by DG (Rs/kWh) = (Electricity generated by Diesel Generators (kWh) / DG Fuel Efficiency(kWh / litre)) * Cost of Diesel / lit (Rs)
                if Decimal(self.dg_fuel_efficiency_kwh_per_ltr) != 0:
                    self.cost_per_kwh_dg = ((Decimal(self.dg_generated_kwh) / Decimal(self.dg_fuel_efficiency_kwh_per_ltr)) * Decimal(self.diesel_cost_per_ltr)).quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)
                else:
                    self.cost_per_kwh_dg = None
            else:
                self.cost_per_kwh_dg = None

            if self.solar_generated_kwh is not None:
                # As requested: Cost of Electricity generated by Solar Plant (Rs/kWh) = Electricity Generated by Solar Plant (kWh) * 5.75
                self.cost_per_kwh_solar = (Decimal(self.solar_generated_kwh) * Decimal('5.75')).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
            elif self.cost_per_kwh_solar is not None:
                # Already set from frontend
                pass
            else:
                self.cost_per_kwh_solar = None

            if self.grid_electricity_kwh is not None and self.solar_generated_kwh is not None and self.grid_per_kwh_cost_cumulative is not None:
                g = Decimal(self.grid_electricity_kwh)
                s = Decimal(self.solar_generated_kwh)
                c = Decimal(self.grid_per_kwh_cost_cumulative)
                partA = (g + s) * c
                partB = ((g - s) * c) + (s * Decimal('5.75'))
                self.cost_savings_from_solar = (partA - partB).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
            else:
                self.cost_savings_from_solar = None
        except Exception:
            # best-effort: leave derived fields as None on error
            pass

    def save(self, *args, **kwargs):
        try:
            self.compute_derived()
        except Exception:
            pass
        super().save(*args, **kwargs)

    def __str__(self):
        return f"EnergyFuel Unit3 {self.date} - {self.factory_status}"

    class Meta:
        verbose_name = 'Energy & Fuel Unit3 Entry'
        verbose_name_plural = 'Energy & Fuel Unit3 Entries'
    solar_specific_yield = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    expected_solar_generation_kwh = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    solar_generation_yield_pct = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)
    co2_emissions_prevented_tco2_mwh = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def compute_derived(self):
        """Compute derived solar metrics where possible (best-effort)."""
        from decimal import Decimal, ROUND_HALF_UP
        try:
            if self.solar_electricity_generated_kwh is not None and self.expected_solar_generation_kwh not in (None, 0):
                self.solar_generation_yield_pct = (Decimal(self.solar_electricity_generated_kwh) / Decimal(self.expected_solar_generation_kwh) * Decimal('100')).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
            else:
                # leave whatever the user provided (or None)
                if self.solar_generation_yield_pct is None:
                    self.solar_generation_yield_pct = None
        except Exception:
            pass

    def save(self, *args, **kwargs):
        try:
            self.compute_derived()
        except Exception:
            pass
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Solar3 {self.date} - {self.factory_status}"

    class Meta:
        verbose_name = 'Solar Unit3 Entry'
        verbose_name_plural = 'Solar Unit3 Entries'


class MSEBDGPage3Entry(models.Model):
    # Basic Info
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    # Page3: Additional Info
    pf_calculated = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    no_of_mseb_power_fails_morning = models.PositiveIntegerField(null=True, blank=True)
    dg01_hr = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    dg02_hr = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    kwh_mseb_morning = models.PositiveIntegerField(null=True, blank=True)
    kwh_recorded = models.PositiveIntegerField(null=True, blank=True)
    co2_from_grid_tco2_mwh = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"P3 {self.date} - {self.factory_status}"
    class Meta:
        verbose_name = "DG Consumption"
        verbose_name_plural = "DG Consumptions"


class MSEBBillUnit3Model(models.Model):
    """MSEB Bill Unit3 entries mirroring the DG page structure but for billing metrics."""
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    per_unit_cost = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    recorded_kwh = models.PositiveIntegerField(null=True, blank=True)
    recorded_kvah = models.PositiveIntegerField(null=True, blank=True)
    pf = models.DecimalField(max_digits=6, decimal_places=4, null=True, blank=True)

    contract_demand_kva = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    billed_demand_kva = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    max_demand_kw = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    max_demand_kva = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)

    total_bill = models.DecimalField(max_digits=14, decimal_places=4, null=True, blank=True)
    per_unit_mseb_cost_direct = models.DecimalField(max_digits=12, decimal_places=6, null=True, blank=True)
    per_unit_mseb_cost_cumulative = models.DecimalField(max_digits=12, decimal_places=6, null=True, blank=True)

    demand_charges_per_kva = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    levied_demand_charges = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    extra_demand_charges_paid = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def compute_derived(self):
        """Best-effort derived computations.

        - billed_demand_kva = contract_demand_kva * 0.75 (if contract provided)
        """
        from decimal import Decimal, ROUND_HALF_UP
        try:
            if self.contract_demand_kva is not None:
                self.billed_demand_kva = (Decimal(self.contract_demand_kva) * Decimal('0.75')).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
        except Exception:
            pass

    def save(self, *args, **kwargs):
        try:
            self.compute_derived()
        except Exception:
            pass
        super().save(*args, **kwargs)

    def __str__(self):
        return f"MSEB Bill3 {self.date} - {self.factory_status}"

    class Meta:
        verbose_name = 'MSEB Bill Unit3 Entry'
        verbose_name_plural = 'MSEB Bill Unit3 Entries'


class UtilityRunHoursUnit3Model(models.Model):
    """Utility Run Hours Unit3: cumulative readings for several machines and per-day units.

    Mirrors DG page behaviour: stores cumulative readings and computes per-day unit differences
    against previous row on save.
    """
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGLog.factory_status_choices)

    # cumulative readings group A
    dg01_a = models.PositiveIntegerField(null=True, blank=True)
    dg02_a = models.PositiveIntegerField(null=True, blank=True)
    ac01_a = models.PositiveIntegerField(null=True, blank=True)
    ac02_a = models.PositiveIntegerField(null=True, blank=True)
    chiller1_a = models.PositiveIntegerField(null=True, blank=True)
    chiller2_a = models.PositiveIntegerField(null=True, blank=True)
    cw1_a = models.PositiveIntegerField(null=True, blank=True)
    cw2_a = models.PositiveIntegerField(null=True, blank=True)

    # derived per-day units
    dg01_a_units = models.IntegerField(null=True, blank=True)
    dg02_a_units = models.IntegerField(null=True, blank=True)
    ac01_a_units = models.IntegerField(null=True, blank=True)
    ac02_a_units = models.IntegerField(null=True, blank=True)
    chiller1_a_units = models.IntegerField(null=True, blank=True)
    chiller2_a_units = models.IntegerField(null=True, blank=True)
    cw1_a_units = models.IntegerField(null=True, blank=True)
    cw2_a_units = models.IntegerField(null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def compute_derived(self):
        try:
            next_entry = UtilityRunHoursUnit3Model.objects.filter(date__gt=self.date).order_by('date').first()
            def diff(next_val, curr):
                try:
                    if next_val is None or curr is None:
                        return None
                    return int(next_val) - int(curr)
                except Exception:
                    return None

            # DG units come from DG model (diesel available), not calculated from cumulative readings
            # self.dg01_a_units = diff(getattr(next_entry, 'dg01_a', None), self.dg01_a)
            # self.dg02_a_units = diff(getattr(next_entry, 'dg02_a', None), self.dg02_a)

            # Calculate units for other equipment (AC, Chiller, CW) as differences
            self.ac01_a_units = diff(getattr(next_entry, 'ac01_a', None), self.ac01_a)
            self.ac02_a_units = diff(getattr(next_entry, 'ac02_a', None), self.ac02_a)
            self.chiller1_a_units = diff(getattr(next_entry, 'chiller1_a', None), self.chiller1_a)
            self.chiller2_a_units = diff(getattr(next_entry, 'chiller2_a', None), self.chiller2_a)
            self.cw1_a_units = diff(getattr(next_entry, 'cw1_a', None), self.cw1_a)
            self.cw2_a_units = diff(getattr(next_entry, 'cw2_a', None), self.cw2_a)

        except Exception:
            pass

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Compute derived units for this row (based on next day)
        self.compute_derived()
        # Save the computed derived values (excluding DG units which come from DG model)
        super(UtilityRunHoursUnit3Model, self).save(update_fields=['ac01_a_units', 'ac02_a_units', 'chiller1_a_units', 'chiller2_a_units', 'cw1_a_units', 'cw2_a_units'])
        # Also recompute the previous row's units (since current row might be the "next" for previous row)
        prev_entry = UtilityRunHoursUnit3Model.objects.filter(date__lt=self.date).order_by('-date').first()
        if prev_entry:
            prev_entry.compute_derived()
            super(UtilityRunHoursUnit3Model, prev_entry).save(update_fields=['ac01_a_units', 'ac02_a_units', 'chiller1_a_units', 'chiller2_a_units', 'cw1_a_units', 'cw2_a_units'])

    def __str__(self):
        return f"UtilityRunHours {self.date} - {self.factory_status}"

    class Meta:
        verbose_name = 'Utility Run Hours Unit3 Entry'
        verbose_name_plural = 'Utility Run Hours Unit3 Entries'


class ReportSettings(models.Model):
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Quarter 1
    q1_start_day = models.PositiveSmallIntegerField(null=True, blank=True)
    q1_start_month = models.PositiveSmallIntegerField(null=True, blank=True)
    q1_end_day = models.PositiveSmallIntegerField(null=True, blank=True)
    q1_end_month = models.PositiveSmallIntegerField(null=True, blank=True)
    
    # Quarter 2
    q2_start_day = models.PositiveSmallIntegerField(null=True, blank=True)
    q2_start_month = models.PositiveSmallIntegerField(null=True, blank=True)
    q2_end_day = models.PositiveSmallIntegerField(null=True, blank=True)
    q2_end_month = models.PositiveSmallIntegerField(null=True, blank=True)
    
    # Quarter 3
    q3_start_day = models.PositiveSmallIntegerField(null=True, blank=True)
    q3_start_month = models.PositiveSmallIntegerField(null=True, blank=True)
    q3_end_day = models.PositiveSmallIntegerField(null=True, blank=True)
    q3_end_month = models.PositiveSmallIntegerField(null=True, blank=True)
    
    # Quarter 4
    q4_start_day = models.PositiveSmallIntegerField(null=True, blank=True)
    q4_start_month = models.PositiveSmallIntegerField(null=True, blank=True)
    q4_end_day = models.PositiveSmallIntegerField(null=True, blank=True)
    q4_end_month = models.PositiveSmallIntegerField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return 'Report Settings'

    class Meta:
        verbose_name = 'Report Setting'
        verbose_name_plural = 'Report Settings'

