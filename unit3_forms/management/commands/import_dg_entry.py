import datetime
import openpyxl
from django.core.management.base import BaseCommand
from unit3_forms.models.models_unit3 import MSEBDGLog


class Command(BaseCommand):
    help = 'Import MSEBDGLog data (rows 2–5137) from Excel file'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Path to Excel file')

    # ---------------------- Date Parser ----------------------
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
                return datetime.datetime.strptime(value, "%A, %d %B, %Y").date()
            except Exception:
                return None
        return None

    # ---------------------- String Parser ----------------------
    def parse_string(self, value):
        if value is None:
            return None
        return str(value).strip()

    # ---------------------- Number Parser ----------------------
    def parse_number(self, value):
        if value is None:
            return None
        try:
            return float(str(value).replace(',', '').strip())
        except Exception:
            return None

    # ---------------------- Time to Decimal Parser ----------------------
    def parse_time_to_decimal(self, value):
        """
        Convert 'HH:MM:SS' or Excel time → decimal-style H.MM (e.g. '01:02:00' -> 1.02)
        """
        if value is None:
            return None

        # If it's a datetime.time object
        if isinstance(value, datetime.time):
            hours = value.hour
            minutes = value.minute
            return float(f"{hours}.{minutes:02d}")

        # If Excel time stored as float (fraction of day)
        if isinstance(value, (float, int)):
            total_seconds = value * 24 * 3600
            hours = int(total_seconds // 3600)
            minutes = int((total_seconds % 3600) // 60)
            return float(f"{hours}.{minutes:02d}")

        # If it's a string like '01:02:00'
        try:
            parts = str(value).strip().split(':')
            if len(parts) >= 2:
                hours = int(parts[0])
                minutes = int(parts[1])
                return float(f"{hours}.{minutes:02d}")
        except Exception:
            pass

        return None

    # ---------------------- Main Handler ----------------------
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

                entry = MSEBDGLog(
                    date=date,
                    financial_year=self.parse_string(row[1]),
                    factory_status=self.parse_string(row[2]).lower() if row[2] else None,

                    kvah_mseb_morning=self.parse_number(row[3]),
                    kvah_recorded=self.parse_number(row[4]),
                    kwh_mseb_morning=self.parse_number(row[5]),
                    kwh_recorded=self.parse_number(row[6]),

                    pf_calculated=self.parse_time_to_decimal(row[7]),
                    no_of_mseb_power_fails_morning=int(row[8]) if row[8] else None,

                    # ✅ Convert Excel times like 01:02:00 -> 1.02
                    dg01_hr=self.parse_time_to_decimal(row[10]),
                    dg02_hr=self.parse_time_to_decimal(row[11]),

                    dg1_reading=self.parse_number(row[14]),
                    dg1_units=int(row[15]) if row[15] else None,
                    dg2_reading=self.parse_number(row[16]),
                    dg2_units=int(row[17]) if row[17] else None,
                    dg_gen_electricity=self.parse_number(row[18]),

                    dg1_diesel_used=self.parse_number(row[19]),
                    dg2_diesel_used=self.parse_number(row[20]),
                    dg01_refilled=self.parse_number(row[21]),
                    dg02_refilled=self.parse_number(row[22]),
                    emergency_tank=self.parse_number(row[23]),
                    total_refilled=self.parse_number(row[24]),
                    fire_hydrant_pump=self.parse_number(row[25]),
                    diesel_refilled=self.parse_number(row[26]),

                    remark=self.parse_string(row[27])
                )

                entry.save()
                imported += 1

            except Exception as e:
                skipped += 1
                self.stdout.write(self.style.ERROR(f"Skipped row {row_index}: {e}"))

        self.stdout.write(self.style.SUCCESS(
            f"Imported {imported} rows, Skipped {skipped} rows from {file_path}"
        ))
