from openpyxl import load_workbook
import os

file_path = os.path.expanduser('~/Desktop/Utility Raw Data/Import Data Files/dg_unit3.xlsx')
workbook = load_workbook(file_path)
worksheet = workbook.active

print("Column Headers in Excel File:")
print("=" * 80)
for idx, cell in enumerate(worksheet[1], 1):
    print(f"Column {idx}: '{cell.value}'")
print("\n")

# Also show first few data rows
print("First 3 rows of data:")
print("=" * 80)
for row_idx in range(2, 5):
    row_data = []
    for cell in worksheet[row_idx]:
        row_data.append(str(cell.value)[:30] if cell.value else '')
    print(f"Row {row_idx}: {row_data}")
