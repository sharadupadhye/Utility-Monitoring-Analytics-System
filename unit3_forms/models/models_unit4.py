from django.db import models
from django.core.exceptions import ValidationError

# Unit 4 Models - Placeholder for future development
# This file contains models specific to Unit 4 operations

class Unit4BaseModel(models.Model):
    """
    Base model for Unit 4 with common fields
    """
    date = models.DateField()
    financial_year = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

# Add Unit 4 specific models here as needed

class MSEBDGPage1EntryUnit4(models.Model):
    """Unit-4 MSEB page1 model, mirrors Unit3 MSEBDGPage1Entry."""
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)

    factory_status_choices = [
        ('working', 'Working'),
        ('weekoff', 'Week Off'),
        ('holiday', 'Holiday'),
        ('production_off', 'Production On:Staff Off'),
        ('production_on', 'Production Off:Staff On'),
    ]
    factory_status = models.CharField(max_length=30, choices=factory_status_choices, default='working')

    kvah_mseb_morning = models.PositiveIntegerField(null=True, blank=True)
    kvah_recorded = models.PositiveIntegerField(null=True, blank=True)
    kwh_mseb_morning = models.PositiveIntegerField(null=True, blank=True)
    kwh_recorded = models.PositiveIntegerField(null=True, blank=True)

    pf_calculated = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    co2_from_grid_tco2_mwh = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)
    no_of_mseb_power_fails_morning = models.PositiveIntegerField(null=True, blank=True)

    remark = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Unit4 P1 {self.date} - {self.factory_status}"

    class Meta:
        verbose_name = "MSEB Runtime Unit4"
        verbose_name_plural = "MSEB Runtimes Unit4"


class DG_unit4_model(models.Model):
    date = models.DateField()
    financial_year = models.CharField(max_length=20, blank=True)
    factory_status = models.CharField(max_length=30, choices=MSEBDGPage1EntryUnit4.factory_status_choices)

    dg1_total_runhours = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg2_total_runhours = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg1_diesel_till_date = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg2_diesel_till_date = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg1_diesel_level_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    dg2_diesel_level_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    dg1_diesel_refilled_ltr = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg2_diesel_refilled_ltr = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dg1_daily_runhour_diesel_available_ltr = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    dg2_daily_runhour_diesel_available_ltr = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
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
        return

    def __str__(self):
        return f"DG Unit4 {self.date} - {self.factory_status}"

    class Meta:
        verbose_name = "DG Runtime Unit4"
        verbose_name_plural = "DG Runtimes Unit4"


# class Unit4ProductionModel(Unit4BaseModel):
#     # Add fields specific to Unit 4 production
#     pass

# class Unit4EnergyModel(Unit4BaseModel):
#     # Add fields specific to Unit 4 energy consumption
#     pass