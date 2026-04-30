from unit3_forms.models.models_unit3 import DG_unit3_model

# Count total records
total = DG_unit3_model.objects.count()
print(f"\n✓ Total records in database: {total}")

# Show first 3 records
print("\n✓ First 3 records:")
for obj in DG_unit3_model.objects.all()[:3]:
    print(f"  Date: {obj.date} | FY: {obj.financial_year} | Status: {obj.factory_status}")
    print(f"    DG1 Runhours: {obj.dg1_total_runhours} | DG2 Runhours: {obj.dg2_total_runhours}")
    print(f"    DG1 Diesel (till): {obj.dg1_diesel_till_date} | DG2 Diesel (till): {obj.dg2_diesel_till_date}")
    print(f"    DG1 Refilled: {obj.dg1_diesel_refilled_ltr} | DG2 Refilled: {obj.dg2_diesel_refilled_ltr}")

# Show latest 3 records
print("\n✓ Latest 3 records:")
for obj in DG_unit3_model.objects.all().order_by('-date')[:3]:
    print(f"  Date: {obj.date} | FY: {obj.financial_year} | Status: {obj.factory_status}")
    print(f"    DG1 Runhours: {obj.dg1_total_runhours} | DG2 Runhours: {obj.dg2_total_runhours}")

print("\n✓ Data import verification complete!")
