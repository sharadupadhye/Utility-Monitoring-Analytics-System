import datetime
import openpyxl
from django.core.management.base import BaseCommand
from unit3_forms.models.models_unit3 import MSEBDGEntry


class Command(BaseCommand):
    help = 'Import first 5137 rows (rows 2 to 5137) from Excel file'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Path to Excel file')

    def parse_date(self, value):
        if value is None:
            return None
        if isinstance(value, datetime.datetime):
            return value.date()
        if isinstance(value, datetime.date):
            return value
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return None
            try:
                # Example format: Monday, 6 January, 2025
                return datetime.datetime.strptime(value, "%A, %d %B, %Y").date()
            except:
                return None
        return None

    def parse_time(self, value):
        if value is None:
            return None

        # Already a Python time object
        if isinstance(value, datetime.time):
            return value

        value = str(value).replace("“", "").replace("”", "").strip()

        # Try HH:MM:SS
        try:
            return datetime.datetime.strptime(value, "%H:%M:%S").time()
        except:
            pass

        # Try HH:MM
        try:
            return datetime.datetime.strptime(value, "%H:%M").time()
        except:
            pass

        return None

    def parse_number(self, value):
        if value is None:
            return None
        try:
            return float(value)
        except:
            return None

    def handle(self, *args, **kwargs):
        file_path = kwargs['excel_file']
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb.active

        imported = 0
        skipped = 0

        for row_index, row in enumerate(ws.iter_rows(min_row=2, max_row=5137, values_only=True), start=2):
            try:
                date = self.parse_date(row[0])
                if not date:
                    skipped += 1
                    continue

                entry = MSEBDGEntry(
                    date=date,
                    financial_year=str(row[1]) if row[1] else None,
                    factory_status=str(row[2]).lower() if row[2] else None,
                    area=str(row[3]).lower() if row[3] else None,

                    start_time=self.parse_time(row[4]),
                    end_time=self.parse_time(row[5]),
                    hours=self.parse_time(row[6]),

                    # THESE ARE NUMBERS (kWh / meter readings etc.)
                    comp1_start=self.parse_number(row[12]),
                    comp2_start=self.parse_number(row[13]),
                    comp1_end=self.parse_number(row[14]),
                    comp2_end=self.parse_number(row[15]),
                    comp1_total=self.parse_number(row[16]),
                    comp2_total=self.parse_number(row[17]),

                    water_temp=self.parse_number(row[18]),
                    remarks=row[21]
                )

                entry.save()
                imported += 1

            except Exception as e:
                skipped += 1
                self.stdout.write(self.style.ERROR(f"Skipped row {row_index}: {e}"))

        self.stdout.write(self.style.SUCCESS(
            f"Imported {imported} rows, Skipped {skipped} rows from {file_path}"
        ))
