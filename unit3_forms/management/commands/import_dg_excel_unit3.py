from django.core.management.base import BaseCommand
from django.db import transaction
from unit3_forms.models.models_unit3 import DG_unit3_model
from datetime import datetime
from decimal import Decimal, InvalidOperation
import os

try:
    from openpyxl import load_workbook
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


class Command(BaseCommand):
    help = 'Import DG Unit3 data from Excel file (dg_unit3.xlsx from Utility Raw Data folder)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default=None,
            help='Path to Excel file (default: ~/Desktop/Utility Raw Data/Import Data Files/dg_unit3.xlsx)',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear all existing DG_unit3_model records before importing',
        )

    def parse_date(self, value):
        """Parse date from Excel or string format"""
        if value is None:
            return None
        
        # If already a date/datetime object
        if isinstance(value, datetime):
            return value.date()
        if hasattr(value, 'date'):
            return value.date()
        
        # Try string formats
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return None
            
            # Try common formats
            formats = ['%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y', '%m/%d/%Y', '%d.%m.%Y']
            for fmt in formats:
                try:
                    return datetime.strptime(value, fmt).date()
                except ValueError:
                    continue
        
        return None

    def parse_decimal(self, value):
        """Parse decimal value"""
        if value is None or value == '':
            return None
        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError):
            return None

    def parse_factory_status(self, value):
        """Parse and normalize factory status"""
        if value is None:
            return 'working'
        
        status_mapping = {
            'WORKING': 'working',
            'working': 'working',
            'WEEKOFF': 'weekoff',
            'WEEK OFF': 'weekoff',
            'weekoff': 'weekoff',
            'HOLIDAY': 'holiday',
            'holiday': 'holiday',
            'PRODUCTION OFF:STAFF ON': 'production_on',
            'PRODUCTION ON;STAFF OFF': 'production_off',
            'PRODUCTION ON: STAFF OFF': 'production_off',
            'PRODUCTION ON; STAFF OFF': 'production_off',
            'PRODUCTION OFF: STAFF ON': 'production_on',
            'PRODUCTION OFF; STAFF ON': 'production_on',
            'production_off': 'production_off',
            'production_on': 'production_on',
        }
        
        status_str = str(value).strip().upper() if value else 'WORKING'
        return status_mapping.get(status_str, 'working')

    def handle(self, *args, **options):
        if not OPENPYXL_AVAILABLE:
            self.stdout.write(self.style.ERROR('openpyxl library not installed. Run: pip install openpyxl'))
            return

        # Clear existing data if requested
        if options.get('clear'):
            count = DG_unit3_model.objects.all().count()
            DG_unit3_model.objects.all().delete()
            self.stdout.write(self.style.SUCCESS(f'Deleted {count} existing records'))

        # Determine file path
        file_path = options.get('file')
        if not file_path:
            file_path = os.path.expanduser('~/Desktop/Utility Raw Data/Import Data Files/dg_unit3.xlsx')

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        self.stdout.write(f'Reading Excel file: {file_path}')

        try:
            workbook = load_workbook(file_path)
            worksheet = workbook.active
            
            # Get total rows
            max_row = worksheet.max_row
            self.stdout.write(f'Total rows in Excel: {max_row}')
            
            # Read headers from first row and normalize them
            headers = []
            for cell in worksheet[1]:
                # Normalize: strip whitespace and handle line breaks
                header = str(cell.value).strip().replace('\n', ' ').replace('\r', ' ')
                # Replace multiple spaces with single space
                header = ' '.join(header.split())
                headers.append(header)

            self.stdout.write(f'Found {len(headers)} columns')

            # Define column patterns to match (flexible matching)
            column_patterns = {
                'date': ['Date'],
                'financial_year': ['Financial Year'],
                'factory_status': ['Factory Status'],
                'dg1_daily_runhour_diesel_available_ltr': [['DG-1', 'Total', 'Runhours']],
                'dg2_daily_runhour_diesel_available_ltr': [['DG-2', 'Total', 'Runhours']],
                'dg1_diesel_till_date': [['DG-1 Diesel', 'KWh', 'till date']],
                'dg2_diesel_till_date': [['DG-2 Diesel', 'KWh', 'till date']],
                'dg1_diesel_refilled_ltr': [['DG-1 Diesel', 'Refilled', 'ltr']],
                'dg2_diesel_refilled_ltr': [['DG-2 Diesel', 'Refilled', 'ltr']]
            }

            # Required columns (must be present)
            required_columns = ['date', 'financial_year', 'factory_status', 'dg1_diesel_till_date', 'dg2_diesel_till_date', 'dg1_diesel_refilled_ltr', 'dg2_diesel_refilled_ltr']

            # Find column indices by matching patterns
            column_indices = {}
            for db_field, pattern_list in column_patterns.items():
                for col_idx, header in enumerate(headers):
                    # Check if any pattern matches (pattern can be string or list of words)
                    match_found = False
                    for pattern in pattern_list:
                        if isinstance(pattern, list):
                            # Pattern is a list of words that must all be present
                            if all(word.lower() in header.lower() for word in pattern):
                                match_found = True
                                break
                        else:
                            # Pattern is a single string
                            if pattern.lower() in header.lower():
                                match_found = True
                                break
                    
                    if match_found:
                        column_indices[db_field] = col_idx
                        self.stdout.write(f'✓ Mapped {db_field} -> Column {col_idx + 1}: "{header}"')
                        break
                else:
                    self.stdout.write(self.style.WARNING(f'✗ Column for {db_field} not found'))

            if not all(col in column_indices for col in required_columns):
                self.stdout.write(self.style.ERROR('Missing required columns in Excel file'))
                return

            # Import data
            imported_count = 0
            skipped_count = 0
            errors = []

            with transaction.atomic():
                for row_idx, row in enumerate(worksheet.iter_rows(min_row=2, values_only=False), start=2):
                    try:
                        # Extract values using column indices
                        date_val = row[column_indices['date']].value if 'date' in column_indices else None
                        fin_year = row[column_indices['financial_year']].value if 'financial_year' in column_indices else None
                        status = row[column_indices['factory_status']].value if 'factory_status' in column_indices else None
                        dg1_daily_runhour = row[column_indices['dg1_daily_runhour_diesel_available_ltr']].value if 'dg1_daily_runhour_diesel_available_ltr' in column_indices else None
                        dg2_daily_runhour = row[column_indices['dg2_daily_runhour_diesel_available_ltr']].value if 'dg2_daily_runhour_diesel_available_ltr' in column_indices else None
                        dg1_diesel_till = row[column_indices['dg1_diesel_till_date']].value if 'dg1_diesel_till_date' in column_indices else None
                        dg2_diesel_till = row[column_indices['dg2_diesel_till_date']].value if 'dg2_diesel_till_date' in column_indices else None
                        dg1_refilled = row[column_indices['dg1_diesel_refilled_ltr']].value if 'dg1_diesel_refilled_ltr' in column_indices else None
                        dg2_refilled = row[column_indices['dg2_diesel_refilled_ltr']].value if 'dg2_diesel_refilled_ltr' in column_indices else None

                        # Parse date
                        parsed_date = self.parse_date(date_val)
                        if not parsed_date:
                            errors.append(f'Row {row_idx}: Invalid date "{date_val}"')
                            skipped_count += 1
                            continue

                        # Parse other fields
                        financial_year = str(fin_year).strip() if fin_year else ''
                        factory_status = self.parse_factory_status(status)

                        # Parse numeric fields
                        dg1_daily_runhour_dec = self.parse_decimal(dg1_daily_runhour)
                        dg2_daily_runhour_dec = self.parse_decimal(dg2_daily_runhour)
                        dg1_diesel_till_dec = self.parse_decimal(dg1_diesel_till)
                        dg2_diesel_till_dec = self.parse_decimal(dg2_diesel_till)
                        dg1_refilled_dec = self.parse_decimal(dg1_refilled)
                        dg2_refilled_dec = self.parse_decimal(dg2_refilled)

                        # Check for duplicates
                        existing = DG_unit3_model.objects.filter(date=parsed_date).first()
                        if existing:
                            # Update existing record
                            existing.financial_year = financial_year
                            existing.factory_status = factory_status
                            existing.dg1_daily_runhour_diesel_available_ltr = dg1_daily_runhour_dec
                            existing.dg2_daily_runhour_diesel_available_ltr = dg2_daily_runhour_dec
                            existing.dg1_diesel_till_date = dg1_diesel_till_dec
                            existing.dg2_diesel_till_date = dg2_diesel_till_dec
                            existing.dg1_diesel_refilled_ltr = dg1_refilled_dec
                            existing.dg2_diesel_refilled_ltr = dg2_refilled_dec
                            existing.save()
                        else:
                            # Create new record
                            obj = DG_unit3_model(
                                date=parsed_date,
                                financial_year=financial_year,
                                factory_status=factory_status,
                                dg1_daily_runhour_diesel_available_ltr=dg1_daily_runhour_dec,
                                dg2_daily_runhour_diesel_available_ltr=dg2_daily_runhour_dec,
                                dg1_diesel_till_date=dg1_diesel_till_dec,
                                dg2_diesel_till_date=dg2_diesel_till_dec,
                                dg1_diesel_refilled_ltr=dg1_refilled_dec,
                                dg2_diesel_refilled_ltr=dg2_refilled_dec
                            )
                            obj.save()

                        imported_count += 1

                    except Exception as e:
                        errors.append(f'Row {row_idx}: {str(e)}')
                        skipped_count += 1

            # Print results
            self.stdout.write(self.style.SUCCESS(f'\n✓ Import completed'))
            self.stdout.write(self.style.SUCCESS(f'Imported: {imported_count} records'))
            if skipped_count > 0:
                self.stdout.write(self.style.WARNING(f'Skipped: {skipped_count} records'))
            
            if errors:
                self.stdout.write(self.style.WARNING(f'\nErrors:'))
                for error in errors[:10]:  # Show first 10 errors
                    self.stdout.write(f'  {error}')
                if len(errors) > 10:
                    self.stdout.write(f'  ... and {len(errors) - 10} more errors')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error reading Excel file: {str(e)}'))
