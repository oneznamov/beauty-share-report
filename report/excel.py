from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

BOLD = Font(bold=True)
FILL = PatternFill("solid", fgColor="E8EEF4")


def build(rows, path):
    """Shares are live formulas, so edits on the data sheet flow through."""
    wb = Workbook()
    data = wb.active
    data.title = "Дані"
    data.append(["Місяць", "Канал", "Бренд", "Продажі, грн"])
    for r in rows:
        data.append([r["month"], r["channel"], r["brand"], r["value"]])
    data.auto_filter.ref = data.dimensions
    last = data.max_row

    months = sorted({r["month"] for r in rows})
    brands = list(dict.fromkeys(r["brand"] for r in rows))
    channels = list(dict.fromkeys(r["channel"] for r in rows))
    for title, channel in [("Усі канали", None)] + [(c, c) for c in channels]:
        ws = wb.create_sheet(title)
        ws.append(["Бренд", *months, "Зміна, в.п."])
        extra = f',Дані!$B$2:$B${last},"{channel}"' if channel else ""
        value = f"Дані!$D$2:$D${last}"
        month = f"Дані!$A$2:$A${last}"
        end = get_column_letter(len(months) + 1)
        for i, brand in enumerate(brands, 2):
            cells = [brand]
            for m in range(len(months)):
                c = get_column_letter(m + 2)
                part = f"SUMIFS({value},{month},{c}$1,Дані!$C$2:$C${last},$A{i}{extra})"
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
