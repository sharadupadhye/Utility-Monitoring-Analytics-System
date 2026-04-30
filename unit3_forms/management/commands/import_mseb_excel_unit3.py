from django.core.management.base import BaseCommand
from django.db import transaction
from unit3_forms.models.models_unit3 import MSEBDGPage1Entry
from datetime import datetime
import os

try:
    from openpyxl import load_workbook
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


class Command(BaseCommand):
    help = 'Import MSEB Unit3 data from Excel file (mseb_unit3.xlsx from Utility Raw Data folder)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default=None,
            help='Path to Excel file (default: ~/Desktop/Utility Raw Data/Import Data Files/mseb_unit3.xlsx)',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear all existing MSEBDGPage1Entry records before importing',
        )

    def handle(self, *args, **options):
        if not OPENPYXL_AVAILABLE:
            self.stdout.write(self.style.ERROR('openpyxl library not installed. Run: pip install openpyxl'))
            return

        # Clear existing data if requested
        if options.get('clear'):
            count = MSEBDGPage1Entry.objects.all().count()
            MSEBDGPage1Entry.objects.all().delete()
            self.stdout.write(self.style.SUCCESS(f'Deleted {count} existing records'))

        # Mapping for factory status from Excel to database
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

        # Determine file path
        file_path = options.get('file')
        if not file_path:
            file_path = os.path.expanduser('~/Desktop/Utility Raw Data/Import Data Files/mseb_unit3.xlsx')

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        self.stdout.write(f'Reading Excel file: {file_path}')

        try:
            workbook = load_workbook(file_path)
            worksheet = workbook.active
            
            # Count total rows
            max_row = worksheet.max_row
            self.stdout.write(f'Total rows in Excel: {max_row}')
            
            # Expected headers
            expected_headers = [
                'Date',
                'Financial Year',
                'Factory Status',
                'KVAH from MSEB meter(morning)',
                'KWH from MSEB meter (morning)',
                'No of MSEB powerfails (morning)',
                'MSEB total power failure time'
            ]

            # Map column headers to database fields
            column_mapping = {
                'Date': 'date',
                'Financial Year': 'financial_year',
                'Factory Status': 'factory_status',
                'KVAH from MSEB meter(morning)': 'kvah_mseb_morning',
                'KWH from MSEB meter (morning)': 'kwh_mseb_morning',
                'No of MSEB powerfails (morning)': 'no_of_mseb_power_fails_morning',
                'MSEB total power failure time': 'mseb_total_power_failure_time'
            }

            # Read headers from first row
            headers = [cell.value for cell in worksheet[1]]
            # Remove line breaks and trailing spaces from headers
            headers = [h.replace('\n', ' ').strip() if h else h for h in headers]
            self.stdout.write(f'Headers found: {headers}')

            # Validate headers - be more flexible with matching
            column_indices = {}
            for idx, header in enumerate(headers):
                # Normalize header for matching
                normalized_header = header.replace('\n', ' ').strip()
                for expected in expected_headers:
                    expected_normalized = expected.replace('\n', ' ').strip()
                    if normalized_header == expected_normalized:
                        column_indices[expected] = idx + 1
                        break

            if len(column_indices) != len(expected_headers):
                missing = [h for h in expected_headers if h not in column_indices]
                self.stdout.write(self.style.WARNING(f'Missing headers: {missing}'))

            # Import data from rows
            imported_count = 0
            skipped_count = 0
            updated_count = 0
            errors = []

            with transaction.atomic():
                for row_idx, row in enumerate(worksheet.iter_rows(min_row=2, values_only=False), start=2):
                    try:
                        # Extract values
                        data = {}
                        for header, col_idx in column_indices.items():
                            cell = worksheet.cell(row=row_idx, column=col_idx)
                            cell_value = cell.value
                            # Clean string values
                            if isinstance(cell_value, str):
                                cell_value = cell_value.strip()
                            data[header] = cell_value

                        # Skip if no date
                        if not data.get('Date'):
                            skipped_count += 1
                            continue

                        # Parse date
                        date_val = data.get('Date')
                        if isinstance(date_val, str):
                            try:
                                date_obj = datetime.strptime(date_val, '%Y-%m-%d').date()
                            except:
                                try:
                                    date_obj = datetime.strptime(date_val, '%d-%m-%Y').date()
                                except:
                                    raise ValueError(f'Invalid date format: {date_val}')
                        else:
                            date_obj = date_val.date() if hasattr(date_val, 'date') else date_val

                        # Create or update record - check for existing record
                        factory_status = data.get('Factory Status', 'working')
                        # Normalize factory status
                        factory_status_upper = str(factory_status).upper().strip()
                        factory_status = status_mapping.get(factory_status_upper, factory_status_upper.lower())
                        
                        # Try to find existing record by date and factory_status
                        existing = MSEBDGPage1Entry.objects.filter(
                            date=date_obj,
                            factory_status=factory_status
                        ).first()
                        
                        if existing:
                            # Update existing record
                            obj = existing
                            obj.financial_year = data.get('Financial Year', '') or obj.financial_year
                            updated = True
                        else:
                            # Create new record
                            obj = MSEBDGPage1Entry(
                                date=date_obj,
                                factory_status=factory_status,
                                financial_year=data.get('Financial Year', ''),
                            )
                            updated = False

                        # Update fields
                        obj.financial_year = data.get('Financial Year', '') or obj.financial_year
                        obj.factory_status = factory_status

                        # Parse integer fields
                        for header, field_name in [
                            ('KVAH from MSEB meter(morning)', 'kvah_mseb_morning'),
                            ('KWH from MSEB meter (morning)', 'kwh_mseb_morning'),
                            ('No of MSEB powerfails (morning)', 'no_of_mseb_power_fails_morning'),
                            ('MSEB total power failure time', 'mseb_total_power_failure_time'),
                        ]:
                            val = data.get(header)
                            if val is not None and val != '':
                                try:
                                    setattr(obj, field_name, int(round(float(val))))
                                except (ValueError, TypeError):
                                    self.stdout.write(self.style.WARNING(
                                        f'Row {row_idx}: Could not parse {header} value: {val}'
                                    ))
                                    setattr(obj, field_name, None)
                            else:
                                setattr(obj, field_name, None)

                        obj.full_clean()
                        obj.save()
                        
                        if updated:
                            updated_count += 1
                        else:
                            imported_count += 1

                    except Exception as e:
                        errors.append(f'Row {row_idx}: {str(e)}')
                        skipped_count += 1

            # Print summary
            self.stdout.write(self.style.SUCCESS(f'\n✓ Import completed!'))
            self.stdout.write(f'  Created: {imported_count} records')
            self.stdout.write(f'  Updated: {updated_count} records')
            self.stdout.write(f'  Skipped: {skipped_count} records')
            self.stdout.write(f'  Total processed: {imported_count + updated_count + skipped_count}')

            if errors:
                self.stdout.write(self.style.WARNING(f'\nErrors:'))
                for error in errors[:10]:  # Show first 10 errors
                    self.stdout.write(f'  {error}')
                if len(errors) > 10:
                    self.stdout.write(f'  ... and {len(errors) - 10} more errors')

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error reading Excel file: {str(e)}'))
            import traceback
            traceback.print_exc()
