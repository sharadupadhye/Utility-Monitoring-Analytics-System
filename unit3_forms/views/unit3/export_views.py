from io import BytesIO
from datetime import datetime

from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from unit3_forms.views.unit3.report_views import build_report_rows, get_unit_cost


def parse_date_string(date_str):
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').date()
    except (TypeError, ValueError):
        raise ValueError('Invalid date format')


def calculate_report_totals(table_data):
    def parse_number(value):
        if value in (None, '-', ''):
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def parse_time(value):
        if value in (None, '-', '', '00:00'):
            return 0
        try:
            hours, minutes = value.split(':')
            return int(hours) * 60 + int(minutes)
        except (ValueError, TypeError):
            return 0

    def first_last_diff(values):
        numeric = [parse_number(v) for v in values if parse_number(v) is not None]
        if len(numeric) < 2:
            return '-'
        return f'{numeric[-1] - numeric[0]:.2f}'

    def sum_numbers(values):
        total = sum(v for v in (parse_number(v) for v in values) if v is not None)
        return f'{total:.2f}'

    def sum_times(values):
        minutes = sum(parse_time(v) for v in values)
        hours = minutes // 60
        mins = minutes % 60
        return f'{hours:02d}:{mins:02d}'

    u3_dg1 = first_last_diff([row['u3_dg1_kwh'] for row in table_data])
    u3_dg2 = first_last_diff([row['u3_dg2_kwh'] for row in table_data])
    u4_dg1 = first_last_diff([row['u4_dg1_kwh'] for row in table_data])
    u4_dg2 = first_last_diff([row['u4_dg2_kwh'] for row in table_data])

    u3_total_kwh = '-'
    if u3_dg1 != '-' or u3_dg2 != '-':
        u3_total_kwh = f'{(float(u3_dg1) if u3_dg1 != "-" else 0) + (float(u3_dg2) if u3_dg2 != "-" else 0):.2f}'

    u4_total_kwh = '-'
    if u4_dg1 != '-' or u4_dg2 != '-':
        u4_total_kwh = f'{(float(u4_dg1) if u4_dg1 != "-" else 0) + (float(u4_dg2) if u4_dg2 != "-" else 0):.2f}'

    return {
        'u3_dg1_kwh': u3_dg1,
        'u3_dg1_diff': sum_numbers([row['u3_dg1_diff'] for row in table_data]),
        'u3_dg1_runhours': sum_times([row['u3_dg1_runhours'] for row in table_data]),
        'u3_dg2_kwh': u3_dg2,
        'u3_dg2_diff': sum_numbers([row['u3_dg2_diff'] for row in table_data]),
        'u3_dg2_runhours': sum_times([row['u3_dg2_runhours'] for row in table_data]),
        'u4_dg1_kwh': u4_dg1,
        'u4_dg1_diff': sum_numbers([row['u4_dg1_diff'] for row in table_data]),
        'u4_dg1_runhours': sum_times([row['u4_dg1_runhours'] for row in table_data]),
        'u4_dg2_kwh': u4_dg2,
        'u4_dg2_diff': sum_numbers([row['u4_dg2_diff'] for row in table_data]),
        'u4_dg2_runhours': sum_times([row['u4_dg2_runhours'] for row in table_data]),
        'u3_total_kwh': u3_total_kwh,
        'u4_total_kwh': u4_total_kwh,
    }


def build_excel_response(table_data, unit_cost, start_date, end_date, filename):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = 'Sheet1'

    # Define styles
    header_font = Font(name='Times New Roman', size=10, bold=True)
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
    medium_border = Border(left=Side(style='medium'), right=Side(style='thin'), top=Side(style='medium'), bottom=Side(style='thin'))

    # Row 1
    worksheet['A1'] = 'SR. NO'
    worksheet['A1'].font = header_font
    worksheet['A1'].alignment = header_alignment
    worksheet['A1'].border = medium_border

    worksheet['B1'] = "FY 2025- 2026\nQ2\n(July '25- Sept '25)\nDG DUTY "
    worksheet['B1'].font = header_font
    worksheet['B1'].alignment = header_alignment
    worksheet['B1'].border = medium_border

    worksheet['C1'] = 'UNIT-03'
    worksheet['C1'].font = header_font
    worksheet['C1'].alignment = header_alignment
    worksheet['C1'].border = medium_border

    worksheet['I1'] = 'UNIT-04\t'
    worksheet['I1'].font = header_font
    worksheet['I1'].alignment = header_alignment
    worksheet['I1'].border = medium_border

    # Merge
    worksheet.merge_cells('A1:A3')
    worksheet.merge_cells('B1:B3')
    worksheet.merge_cells('C1:H1')
    worksheet.merge_cells('I1:N1')

    # Row 2
    worksheet['C2'] = 'DG-01; \nSR NO -DV0.8107/1920124.\nController Serial Number: 7161872 '
    worksheet['C2'].font = header_font
    worksheet['C2'].alignment = header_alignment
    worksheet['C2'].border = thin_border
    worksheet.merge_cells('C2:E2')

    worksheet['F2'] = 'DG-02; \nSR NO- DV0.8107/1920140.\nController Serial Number: 7193504'
    worksheet['F2'].font = header_font
    worksheet['F2'].alignment = header_alignment
    worksheet['F2'].border = thin_border
    worksheet.merge_cells('F2:H2')

    worksheet['I2'] = 'DG-01; \nSR NO -DV0.8107/2220127.\nController Serial Number: 8595459'
    worksheet['I2'].font = header_font
    worksheet['I2'].alignment = header_alignment
    worksheet['I2'].border = thin_border
    worksheet.merge_cells('I2:K2')

    worksheet['L2'] = 'DG-02;\nSR NO- DV0.8107/2220121.\nController Serial Number: 8595458'
    worksheet['L2'].font = header_font
    worksheet['L2'].alignment = header_alignment
    worksheet['L2'].border = thin_border
    worksheet.merge_cells('L2:N2')

    # Row 3
    headers = ['KWH', 'Diff', 'DG Run hrs'] * 4
    for col_num, val in enumerate(headers, start=3):
        cell = worksheet.cell(row=3, column=col_num)
        cell.value = val
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = thin_border

    # Data rows start at row 4
    def time_to_excel(time_str):
        if not time_str or time_str == '00:00':
            return 0
        h, m = map(int, time_str.split(':'))
        return (h * 60 + m) / 1440  # Excel time as fraction of day

    for i, row in enumerate(table_data):
        r = 4 + i
        worksheet.cell(row=r, column=1).value = row['sr_no']
        worksheet.cell(row=r, column=1).alignment = Alignment(horizontal='center')
        worksheet.cell(row=r, column=2).value = row['date']
        worksheet.cell(row=r, column=2).number_format = 'DD/MM/YYYY'

        # KWH columns
        worksheet.cell(row=r, column=3).value = float(row['u3_dg1_kwh']) if row['u3_dg1_kwh'] else None
        worksheet.cell(row=r, column=6).value = float(row['u3_dg2_kwh']) if row['u3_dg2_kwh'] else None
        worksheet.cell(row=r, column=9).value = float(row['u4_dg1_kwh']) if row['u4_dg1_kwh'] else None
        worksheet.cell(row=r, column=12).value = float(row['u4_dg2_kwh']) if row['u4_dg2_kwh'] else None

        # Diff columns - formulas
        if i > 0:
            worksheet.cell(row=r, column=4).value = f'=C{r}-C{r-1}'
            worksheet.cell(row=r, column=7).value = f'=F{r}-F{r-1}'
            worksheet.cell(row=r, column=10).value = f'=I{r}-I{r-1}'
            worksheet.cell(row=r, column=13).value = f'=L{r}-L{r-1}'

        # Run hours
        worksheet.cell(row=r, column=5).value = time_to_excel(row['u3_dg1_runhours'])
        worksheet.cell(row=r, column=5).number_format = 'HH:MM'
        worksheet.cell(row=r, column=8).value = time_to_excel(row['u3_dg2_runhours'])
        worksheet.cell(row=r, column=8).number_format = 'HH:MM'
        worksheet.cell(row=r, column=11).value = time_to_excel(row['u4_dg1_runhours'])
        worksheet.cell(row=r, column=11).number_format = 'HH:MM'
        worksheet.cell(row=r, column=14).value = time_to_excel(row['u4_dg2_runhours'])
        worksheet.cell(row=r, column=14).number_format = 'HH:MM'

        # Apply borders and alignment to data row cells
        for col in range(1, 15):
            cell = worksheet.cell(row=r, column=col)
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = thin_border

    # Footer
    data_end_row = 3 + len(table_data)
    footer_row1 = data_end_row + 1  # TOTAL (UNITS):-
    footer_row2 = data_end_row + 2  # total units
    footer_row3 = data_end_row + 3  # @Rs./Unit
    footer_row4 = data_end_row + 4  # Total to be paid

    # Row footer_row1: TOTAL (UNITS):-
    worksheet.cell(row=footer_row1, column=1).value = 'TOTAL (UNITS):-'
    worksheet.cell(row=footer_row1, column=1).font = header_font
    worksheet.cell(row=footer_row1, column=1).alignment = header_alignment
    # Formulas
    worksheet.cell(row=footer_row1, column=3).value = f'=C{data_end_row}-C4'  # U3 DG1 total consumption
    worksheet.cell(row=footer_row1, column=4).value = f'=SUM(D5:D{data_end_row})'  # U3 DG1 diff sum
    worksheet.cell(row=footer_row1, column=5).value = f'=SUM(E4:E{data_end_row})'  # U3 DG1 run hrs sum
    worksheet.cell(row=footer_row1, column=6).value = f'=F{data_end_row}-F4'  # U3 DG2
    worksheet.cell(row=footer_row1, column=7).value = f'=SUM(G5:G{data_end_row})'
    worksheet.cell(row=footer_row1, column=8).value = f'=SUM(H4:H{data_end_row})'
    worksheet.cell(row=footer_row1, column=9).value = f'=I{data_end_row}-I4'  # U4 DG1
    worksheet.cell(row=footer_row1, column=10).value = f'=SUM(J5:J{data_end_row})'
    worksheet.cell(row=footer_row1, column=11).value = f'=SUM(K4:K{data_end_row})'
    worksheet.cell(row=footer_row1, column=12).value = f'=L{data_end_row}-L4'  # U4 DG2
    worksheet.cell(row=footer_row1, column=13).value = f'=SUM(M5:M{data_end_row})'
    worksheet.cell(row=footer_row1, column=14).value = f'=SUM(N4:N{data_end_row})'
    worksheet.cell(row=footer_row1, column=5).number_format = 'HH:MM'
    worksheet.cell(row=footer_row1, column=8).number_format = 'HH:MM'
    worksheet.cell(row=footer_row1, column=11).number_format = 'HH:MM'
    worksheet.cell(row=footer_row1, column=14).number_format = 'HH:MM'
    # Apply borders and alignment to footer_row1
    for col in [1,3,4,5,6,7,8,9,10,11,12,13,14]:
        cell = worksheet.cell(row=footer_row1, column=col)
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = thin_border
    # Merge A98:B99
    worksheet.merge_cells(f'A{footer_row1}:B{footer_row2}')

    # Row footer_row2: total units
    worksheet.cell(row=footer_row2, column=3).value = f'=SUM(C{footer_row1}+F{footer_row1})'  # U3 total
    worksheet.cell(row=footer_row2, column=9).value = f'=SUM(I{footer_row1}+L{footer_row1})'  # U4 total
    worksheet.cell(row=footer_row2, column=3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    worksheet.cell(row=footer_row2, column=3).border = thin_border
    worksheet.cell(row=footer_row2, column=9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    worksheet.cell(row=footer_row2, column=9).border = thin_border
    worksheet.merge_cells(f'C{footer_row2}:H{footer_row2}')
    worksheet.merge_cells(f'I{footer_row2}:N{footer_row2}')

    # Row footer_row3: @Rs./Unit
    worksheet.cell(row=footer_row3, column=1).value = f'.@ {unit_cost}Rs/ UNIT'
    worksheet.cell(row=footer_row3, column=1).font = header_font
    worksheet.cell(row=footer_row3, column=1).alignment = header_alignment
    worksheet.cell(row=footer_row3, column=1).border = thin_border
    worksheet.cell(row=footer_row3, column=3).value = f'=C{footer_row2}*{unit_cost}'  # U3 cost
    worksheet.cell(row=footer_row3, column=3).number_format = '0.00'
    worksheet.cell(row=footer_row3, column=3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    worksheet.cell(row=footer_row3, column=3).border = thin_border
    worksheet.cell(row=footer_row3, column=9).value = f'=I{footer_row2}*{unit_cost}'  # U4 cost
    worksheet.cell(row=footer_row3, column=9).number_format = '0.00'
    worksheet.cell(row=footer_row3, column=9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    worksheet.cell(row=footer_row3, column=9).border = thin_border
    worksheet.merge_cells(f'A{footer_row3}:B{footer_row3}')
    worksheet.merge_cells(f'C{footer_row3}:H{footer_row3}')
    worksheet.merge_cells(f'I{footer_row3}:N{footer_row3}')

    # Row footer_row4: Total to be paid
    worksheet.cell(row=footer_row4, column=1).value = 'TOTAL to be paid'
    worksheet.cell(row=footer_row4, column=1).font = header_font
    worksheet.cell(row=footer_row4, column=1).alignment = header_alignment
    worksheet.cell(row=footer_row4, column=1).border = thin_border
    worksheet.cell(row=footer_row4, column=3).value = f'=SUM(C{footer_row3}:I{footer_row3})'  # Sum of costs
    worksheet.cell(row=footer_row4, column=3).number_format = '0.00'
    worksheet.cell(row=footer_row4, column=3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    worksheet.cell(row=footer_row4, column=3).border = thin_border
    worksheet.merge_cells(f'A{footer_row4}:B{footer_row4}')
    worksheet.merge_cells(f'C{footer_row4}:E{footer_row4}')

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def build_pdf_response(table_data, unit_cost, start_date, end_date, filename):
    output = BytesIO()
    document = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        leftMargin=18,
        rightMargin=18,
        topMargin=18,
        bottomMargin=18,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        name='TitleStyle',
        parent=styles['Heading1'],
        alignment=1,
        fontSize=16,
        spaceAfter=12,
    )
    normal_style = ParagraphStyle(
        name='NormalStyle',
        parent=styles['BodyText'],
        fontSize=10,
        leading=12,
    )

    story = [
        Paragraph('DG Duty Report', title_style),
        Paragraph(f'Start Date: {start_date.strftime("%d-%m-%Y")}', normal_style),
        Paragraph(f'End Date: {end_date.strftime("%d-%m-%Y")}', normal_style),
        Spacer(1, 12),
    ]

    row1 = [
        'SR. NO', 'Date',
        'UNIT-03', '', '',
        '', '', '',
        'UNIT-04', '', '',
        '', '', ''
    ]
    row2 = [
        '', '',
        'DG-01; SR.NO -DV0 8107/1920124.\nController Serial Number: 7161872', '', '',
        'DG-02;\nSR.NO- DV 8107/1920140.\nController Serial Number: 7193504', '', '',
        'DG-01;\nSR.NO -DV0 8107/2220127.\nController Serial Number: 8595459', '', '',
        'DG-02;\nSR.NO- DV0 8107/2220121.\nController Serial Number: 8595458', '', ''
    ]
    row3 = [
        '', '',
        'KWH', 'Diff', 'DG Run hrs',
        'KWH', 'Diff', 'DG Run hrs',
        'KWH', 'Diff', 'DG Run hrs',
        'KWH', 'Diff', 'DG Run hrs'
    ]

    table_data_rows = [row1, row2, row3]
    for row in table_data:
        table_data_rows.append([
            row['sr_no'],
            row['date'],
            row['u3_dg1_kwh'],
            row['u3_dg1_diff'],
            row['u3_dg1_runhours'],
            row['u3_dg2_kwh'],
            row['u3_dg2_diff'],
            row['u3_dg2_runhours'],
            row['u4_dg1_kwh'],
            row['u4_dg1_diff'],
            row['u4_dg1_runhours'],
            row['u4_dg2_kwh'],
            row['u4_dg2_diff'],
            row['u4_dg2_runhours'],
        ])

    totals = calculate_report_totals(table_data)
    footer_start = len(table_data_rows)
    table_data_rows.append([''] * 14)
    table_data_rows.append([
        'Only Total', '',
        totals['u3_dg1_kwh'], totals['u3_dg1_diff'], totals['u3_dg1_runhours'],
        totals['u3_dg2_kwh'], totals['u3_dg2_diff'], totals['u3_dg2_runhours'],
        totals['u4_dg1_kwh'], totals['u4_dg1_diff'], totals['u4_dg1_runhours'],
        totals['u4_dg2_kwh'], totals['u4_dg2_diff'], totals['u4_dg2_runhours'],
    ])
    table_data_rows.append([
        'Total units', '',
        totals['u3_total_kwh'], '', '', '', '', '',
        totals['u4_total_kwh'], '', '', '', '', ''
    ])
    u3_cost = float(totals['u3_total_kwh']) * unit_cost if totals['u3_total_kwh'] != '-' else 0.0
    u4_cost = float(totals['u4_total_kwh']) * unit_cost if totals['u4_total_kwh'] != '-' else 0.0
    table_data_rows.append([
        f'@{unit_cost}Rs./Unit', '',
        f'{u3_cost:.2f}', '', '', '', '', '',
        f'{u4_cost:.2f}', '', '', '', '', ''
    ])
    table_data_rows.append([
        f'Total to be paid: {(u3_cost + u4_cost):.2f}', '', '', '', '', '', '', '', '', '', '', '', '',
    ])

    column_widths = [36, 70] + [54] * 12
    table = Table(table_data_rows, colWidths=column_widths, repeatRows=3)
    table.setStyle(TableStyle([
        ('SPAN', (0, 0), (0, 2)),
        ('SPAN', (1, 0), (1, 2)),
        ('SPAN', (2, 0), (7, 0)),
        ('SPAN', (8, 0), (13, 0)),
        ('SPAN', (2, 1), (4, 1)),
        ('SPAN', (5, 1), (7, 1)),
        ('SPAN', (8, 1), (10, 1)),
        ('SPAN', (11, 1), (13, 1)),
        ('SPAN', (0, footer_start + 1), (1, footer_start + 1)),
        ('SPAN', (0, footer_start + 2), (1, footer_start + 2)),
        ('SPAN', (0, footer_start + 3), (1, footer_start + 3)),
        ('SPAN', (0, footer_start + 4), (13, footer_start + 4)),
        ('SPAN', (2, footer_start + 1), (7, footer_start + 1)),
        ('SPAN', (8, footer_start + 1), (13, footer_start + 1)),
        ('SPAN', (2, footer_start + 2), (7, footer_start + 2)),
        ('SPAN', (8, footer_start + 2), (13, footer_start + 2)),
        ('SPAN', (2, footer_start + 3), (7, footer_start + 3)),
        ('SPAN', (8, footer_start + 3), (13, footer_start + 3)),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#185BAE')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTNAME', (0, 2), (-1, 2), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.black),
        ('BOX', (0, 0), (-1, -1), 0.25, colors.black),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#3d85db')),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#5a9dd8')),
        ('BACKGROUND', (0, 3), (-1, footer_start - 1), colors.whitesmoke),
        ('BACKGROUND', (0, footer_start), (-1, footer_start), colors.whitesmoke),
        ('BACKGROUND', (0, footer_start + 1), (-1, footer_start + 1), colors.lightblue),
        ('BACKGROUND', (0, footer_start + 2), (-1, footer_start + 2), colors.lightblue),
        ('BACKGROUND', (0, footer_start + 3), (-1, footer_start + 3), colors.lightblue),
        ('BACKGROUND', (0, footer_start + 4), (-1, footer_start + 4), colors.lightgrey),
    ]))

    story.append(table)
    document.build(story)

    output.seek(0)
    response = HttpResponse(output.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def report_export(request):
    params = request.GET if request.method == 'GET' else request.POST
    start_date_str = params.get('start_date')
    end_date_str = params.get('end_date')
    export_format = (params.get('format') or 'excel').lower()

    try:
        start_date = parse_date_string(start_date_str)
        end_date = parse_date_string(end_date_str)
    except ValueError:
        return HttpResponse('Invalid start or end date', status=400)

    if export_format not in ('excel', 'pdf'):
        return HttpResponse('Invalid export format', status=400)

    data_rows = build_report_rows(start_date, end_date)
    unit_cost = get_unit_cost()
    filename = f'dg-duty-report-{start_date.strftime("%Y%m%d")}-{end_date.strftime("%Y%m%d")}.{"xlsx" if export_format == "excel" else "pdf"}'

    if export_format == 'pdf':
        return build_pdf_response(data_rows, unit_cost, start_date, end_date, filename)

    return build_excel_response(data_rows, unit_cost, start_date, end_date, filename)
