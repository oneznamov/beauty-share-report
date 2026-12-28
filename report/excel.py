from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from .metrics import largest, shares

BOLD = Font(bold=True)
FILL = PatternFill("solid", fgColor="E8EEF4")


def build(rows, path):
    """Shares are live formulas, so edits on the data sheet flow through."""
    wb = Workbook()
    data = wb.active
    data.title = "Data"
    data.append(["Month", "Fuel", "Brand", "Registrations"])
    for r in rows:
        data.append([r["month"], r["fuel"], r["brand"], r["registrations"]])
    data.auto_filter.ref = data.dimensions
    last = data.max_row

    months = sorted({r["month"] for r in rows})
    brands = largest(shares(rows), None)
    brands += sorted({r["brand"] for r in rows} - set(brands))  # no registrations in the last month
    fuels = list(dict.fromkeys(r["fuel"] for r in rows))
    for title, fuel in [("All fuels", None)] + [(c, c) for c in fuels]:
        ws = wb.create_sheet(title)
        ws.append(["Brand", *months, "Change, pp"])
        extra = f',Data!$B$2:$B${last},"{fuel}"' if fuel else ""
        value = f"Data!$D$2:$D${last}"
        month = f"Data!$A$2:$A${last}"
        end = get_column_letter(len(months) + 1)
        for i, brand in enumerate(brands, 2):
            cells = [brand]
            for m in range(len(months)):
                c = get_column_letter(m + 2)
                part = f"SUMIFS({value},{month},{c}$1,Data!$C$2:$C${last},$A{i}{extra})"
                total = f"SUMIFS({value},{month},{c}$1{extra})"
                cells.append(f"=IFERROR({part}/{total},0)")
            ws.append(cells + [f"=({end}{i}-B{i})*100"])
            for cell in ws[i][1:-1]:
                cell.number_format = "0.0%"
            ws[i][-1].number_format = "+0.0;-0.0;0.0"
    for ws in wb:
        ws.freeze_panes = "B2" if ws is not data else "A2"
        for cell in ws[1]:
            cell.font, cell.fill = BOLD, FILL
        for i in range(1, ws.max_column + 1):
            ws.column_dimensions[get_column_letter(i)].width = 15
    wb.save(path)
