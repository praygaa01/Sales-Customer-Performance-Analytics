"""Create reports/control_totals.xlsx, used to check the Power BI report against Python.

The first sheet lists the expected KPI values. Type the number shown in Power BI in the
yellow column and the sheet reports whether it matches.

Usage: python src/export_control_totals.py
"""
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import config as cfg
from analysis import build_tables, load_star

FONT = "Arial"
HEADER = PatternFill("solid", start_color="1F3A5F")
INPUT = PatternFill("solid", start_color="FFF2CC")
MONEY, WHOLE, RATIO = "#,##0", "#,##0", "0.00%"
LABELS = [
    ("total_revenue", "Total Revenue", MONEY), ("total_profit", "Total Profit", MONEY),
    ("profit_margin", "Profit Margin", RATIO), ("total_orders", "Total Orders", WHOLE),
    ("average_order_value", "Average Order Value", MONEY), ("total_customers", "Total Customers", WHOLE),
    ("total_quantity", "Total Quantity Sold", WHOLE), ("gross_sales", "Gross Sales", MONEY),
    ("total_discount", "Total Discount", MONEY), ("total_cogs", "Total COGS", MONEY),
    ("total_shipping_cost", "Total Shipping Cost", MONEY), ("new_customers", "New Customers", WHOLE),
    ("returning_customers", "Returning Customers", WHOLE),
    ("repeat_purchase_rate", "Repeat Purchase Rate", RATIO),
    ("revenue_per_customer", "Average Revenue per Customer", MONEY),
    ("cancellation_rate", "Cancellation Rate", RATIO), ("return_rate", "Return Rate", RATIO),
    ("lost_shipping_on_returns", "Lost Shipping on Returns", MONEY),
]


def header(sheet, row, names):
    for column, name in enumerate(names, 1):
        cell = sheet.cell(row, column, name)
        cell.font = Font(name=FONT, bold=True, color="FFFFFF")
        cell.fill = HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def finish(sheet, widths, freeze):
    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    sheet.freeze_panes = freeze
    sheet.sheet_view.showGridLines = False
    for row in sheet.iter_rows():
        for cell in row:
            if cell.value is not None and cell.font.name != FONT:
                cell.font = Font(name=FONT, size=10)


def kpi_sheet(sheet, kpis):
    sheet["A1"] = "NexaTech Retail (fictional): KPI control totals, 2025"
    sheet["A1"].font = Font(name=FONT, bold=True, size=14)
    sheet["A2"] = ("Clear all slicers in Power BI, then type each value in the yellow column. "
                   "Amounts in IDR; enter percentages as a percent, e.g. 14.56%.")
    sheet["A3"] = "Accepted difference (relative)"
    sheet["B3"] = 0.001
    sheet["B3"].number_format = "0.0%"
    header(sheet, 5, ["KPI (Power BI measure)", "Expected value (Python)", "Value in Power BI", "Difference", "Result"])
    for row, (key, label, fmt) in enumerate(LABELS, 6):
        sheet.cell(row, 1, label)
        sheet.cell(row, 2, float(kpis[key])).number_format = fmt
        cell = sheet.cell(row, 3)
        cell.fill, cell.number_format = INPUT, fmt
        sheet.cell(row, 4, f'=IF(C{row}="","",C{row}-B{row})').number_format = fmt
        sheet.cell(row, 5, f'=IF(C{row}="","Not checked",IF(ABS(D{row})<=ABS(B{row})*$B$3,"OK","CHECK"))')
    last = 5 + len(LABELS)
    sheet.conditional_formatting.add(f"E6:E{last}", CellIsRule(operator="equal", formula=['"OK"'], font=Font(color="008A17", bold=True)))
    sheet.conditional_formatting.add(f"E6:E{last}", CellIsRule(operator="equal", formula=['"CHECK"'], font=Font(color="C00000", bold=True)))
    sheet.cell(last + 2, 1, "Source: data/powerbi/*.csv through src/analysis.py. Revenue and profit include Completed orders only.")
    finish(sheet, [34, 26, 22, 18, 14], "A6")


def breakdown_sheet(sheet, table, title, name):
    """Revenue, profit, orders and quantity by one dimension; margin, AOV and totals are formulas."""
    sheet["A1"] = title
    sheet["A1"].font = Font(name=FONT, bold=True, size=14)
    header(sheet, 3, [name, "Revenue (IDR)", "Profit (IDR)", "Orders", "Quantity", "Profit margin", "Revenue per order (IDR)", "Revenue share"])
    first, last = 4, 3 + len(table)
    for row, (label, data) in enumerate(table.iterrows(), first):
        sheet.cell(row, 1, label)
        for column, key in enumerate(("revenue", "profit", "orders", "quantity"), 2):
            sheet.cell(row, column, int(data[key])).number_format = WHOLE
        sheet.cell(row, 6, f"=C{row}/B{row}").number_format = "0.0%"
        sheet.cell(row, 7, f"=B{row}/D{row}").number_format = WHOLE
        sheet.cell(row, 8, f"=B{row}/SUM(B${first}:B${last})").number_format = "0.0%"
    total = last + 1
    sheet.cell(total, 1, "Total")
    for column in (2, 3):
        letter = get_column_letter(column)
        sheet.cell(total, column, f"=SUM({letter}{first}:{letter}{last})").number_format = WHOLE
    sheet.cell(total, 5, f"=SUM(E{first}:E{last})").number_format = WHOLE
    sheet.cell(total, 6, f"=C{total}/B{total}").number_format = "0.0%"
    for column in range(1, 9):
        sheet.cell(total, column).font = Font(name=FONT, size=10, bold=True)
    if name in ("Category", "Product"):
        sheet.cell(total + 2, 1, "Orders are not totalled: one order can contain several products.")
    else:
        sheet.cell(total, 4, f"=SUM(D{first}:D{last})").number_format = WHOLE
        sheet.cell(total, 4).font = Font(name=FONT, size=10, bold=True)
    finish(sheet, [32, 20, 18, 12, 12, 14, 18, 14], "B4")


def main():
    tables = build_tables(load_star())
    book = Workbook()
    book.active.title = "KPI Check"
    kpi_sheet(book.active, tables["kpi_summary"]["value"])
    monthly = tables["monthly"].rename(index=lambda m: f"{cfg.START_DATE[:4]}-{m:02d}")
    product = tables["product"].reset_index("category", drop=True)
    for name, label, table in (("Monthly", "Month", monthly), ("Category", "Category", tables["category"]),
                               ("Region", "Region", tables["region"]), ("Product", "Product", product),
                               ("Segment", "Segment", tables["customer_segment"])):
        breakdown_sheet(book.create_sheet(name), table, f"{label} control totals, 2025 (Completed orders)", label)
    path = cfg.ROOT / "reports" / "control_totals.xlsx"
    book.save(path)
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
