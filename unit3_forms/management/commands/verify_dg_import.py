from django.core.management.base import BaseCommand
from unit3_forms.models.models_unit3 import DG_unit3_model

class Command(BaseCommand):
    help = 'Verify DG Unit3 data import'

    def handle(self, *args, **options):
        # Count total records
        total = DG_unit3_model.objects.count()
        self.stdout.write(self.style.SUCCESS(f'\n✓ Total records in database: {total}'))

        # Show first 3 records
        self.stdout.write('\n✓ First 3 records:')
        for obj in DG_unit3_model.objects.all()[:3]:
            self.stdout.write(f'  Date: {obj.date} | FY: {obj.financial_year} | Status: {obj.factory_status}')
            self.stdout.write(f'    DG1 Runhours: {obj.dg1_total_runhours} | DG2 Runhours: {obj.dg2_total_runhours}')
            self.stdout.write(f'    DG1 Diesel (till): {obj.dg1_diesel_till_date} | DG2 Diesel (till): {obj.dg2_diesel_till_date}')
            self.stdout.write(f'    DG1 Refilled: {obj.dg1_diesel_refilled_ltr} | DG2 Refilled: {obj.dg2_diesel_refilled_ltr}\n')

        # Show latest 3 records
        self.stdout.write('\n✓ Latest 3 records:')
        for obj in DG_unit3_model.objects.all().order_by('-date')[:3]:
            self.stdout.write(f'  Date: {obj.date} | FY: {obj.financial_year} | Status: {obj.factory_status}')
            self.stdout.write(f'    DG1 Runhours: {obj.dg1_total_runhours} | DG2 Runhours: {obj.dg2_total_runhours}\n')

        self.stdout.write(self.style.SUCCESS('\n✓ Data import verification complete!'))
