from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.util import Inches, Pt

from .metrics import change_pp, headline, largest, shares

ACCENT, GREY, DARK = RGBColor(0xB8, 0x32, 0x5E), RGBColor(0xA6, 0xAD, 0xB5), RGBColor(0x22, 0x2B, 0x35)


def text(slide, x, y, w, h, value, size, bold=False):
    p = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame.paragraphs[0]
    run = p.add_run()
    run.text = value
    run.font.size, run.font.bold, run.font.color.rgb = Pt(size), bold, DARK


def build(rows, brand, path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    total = shares(rows)
    months = list(total)
    brands = [brand] + [b for b in largest(total, 5) if b != brand][:4]
    fuels = list(dict.fromkeys(r["fuel"] for r in rows))

    text(slide, 0.6, 0.4, 12, 0.7, headline(rows, brand), 28, True)
    text(slide, 0.6, 1.1, 12, 0.4, f"New passenger cars in Ukraine, {months[0]} – {months[-1]}, share of registrations",
         14)

    text(slide, 0.6, 1.75, 7, 0.4, f"{brand} and the largest competitors", 16, True)
    cd = CategoryChartData(number_format="0%")
    cd.categories = months
    for b in brands:
        cd.add_series(b, [total[m].get(b, 0) for m in months])
    chart = slide.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(0.5), Inches(2.2),
                                   Inches(7.4), Inches(4.5), cd).chart
    chart.has_legend = True
    chart.legend.position, chart.legend.include_in_layout = XL_LEGEND_POSITION.BOTTOM, False
    chart.font.size = Pt(12)
    top = max(v for by_brand in total.values() for v in by_brand.values())
    chart.value_axis.minimum_scale = 0
    chart.value_axis.maximum_scale = min(1.0, (int(top * 10) + 1) / 10)
    chart.value_axis.major_unit = 0.1
    chart.value_axis.tick_labels.number_format = "0%"
    chart.value_axis.tick_labels.number_format_is_linked = False
    chart.value_axis.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE6, 0xEA)
    greys = [GREY, RGBColor(0x6F, 0x7B, 0x88), RGBColor(0x3F, 0x6C, 0x8F), RGBColor(0xC9, 0xB4, 0x8A)]
    others = [b for b in brands if b != brand]
    for s in chart.plots[0].series:
        s.smooth = False
        s.format.line.color.rgb = ACCENT if s.name == brand else greys[others.index(s.name) % len(greys)]
        s.format.line.width = Pt(3.5 if s.name == brand else 1.75)

    text(slide, 8.4, 1.75, 4.5, 0.4, f"{brand} by fuel type", 16, True)
    table = slide.shapes.add_table(len(fuels) + 1, 3, Inches(8.4), Inches(2.3),
                                   Inches(4.3), Inches(0.5 * (len(fuels) + 1))).table
    lines = [["Fuel", "Share", "Change, pp"]]
    for c in fuels:
        by_month = shares(rows, c)
        lines.append([c, f"{100 * by_month[list(by_month)[-1]].get(brand, 0):.1f}%",
                      f"{change_pp(by_month, brand):+.1f}"])
    for i, line in enumerate(lines):
        for j, value in enumerate(line):
            cell = table.cell(i, j)
            cell.text = value
            cell.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
            cell.fill.solid()
            cell.fill.fore_color.rgb = DARK if i == 0 else RGBColor(0xF5, 0xF6, 0xF8)
            cell.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255) if i == 0 else DARK
    text(slide, 0.6, 6.9, 12, 0.35, "Source: Ministry of Internal Affairs of Ukraine, open data, CC BY", 11)
    prs.save(path)
