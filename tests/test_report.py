import pytest
from openpyxl import load_workbook
from pptx import Presentation

from report import excel, slide
from report.metrics import change_pp, headline, largest, read_sales, shares


def r(month, fuel, brand, value):
    return dict(month=month, fuel=fuel, brand=brand, registrations=value)


ROWS = [r("2026-01", "A", "X", 20), r("2026-01", "A", "Y", 80),
        r("2026-02", "A", "X", 30), r("2026-02", "A", "Y", 30), r("2026-02", "B", "Y", 40)]


def test_shares_and_change():
    assert shares(ROWS)["2026-02"] == {"X": 0.3, "Y": 0.7}
    assert shares(ROWS, "A")["2026-02"] == {"X": 0.5, "Y": 0.5}
    assert change_pp(shares(ROWS), "X") == pytest.approx(10)


def test_headline_direction():
    assert headline(ROWS, "X") == "X: 30.0% share, up 10.0 pp over the period"
    assert "down 10.0 pp" in headline(ROWS, "Y")
    assert "no change" in headline(ROWS[:2], "X")


@pytest.mark.parametrize("body", ["2026-01,A,X,1\n2026-01,A,X,2\n", "2026-01,A,X,-1\n", "2026-1,A,X,1\n",
                                  "2026-01,A,X,abc\n", "2026-01,A,X,nan\n", ""])
def test_bad_input_is_refused(tmp_path, body):
    path = tmp_path / "s.csv"
    path.write_text("month,fuel,brand,registrations\n" + body, encoding="utf-8")
    with pytest.raises(ValueError):
        read_sales(path)


def test_missing_column_is_named(tmp_path):
    path = tmp_path / "s.csv"
    path.write_text("month,brand,registrations\n2026-01,X,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="fuel"):
        read_sales(path)


def test_files_open(tmp_path):
    excel.build(ROWS, tmp_path / "s.xlsx")
    wb = load_workbook(tmp_path / "s.xlsx")
    assert wb.sheetnames == ["Data", "All fuels", "A", "B"]
    assert wb["A"]["B2"].value.startswith("=IFERROR(SUMIFS(")
    slide.build(ROWS, "X", tmp_path / "s.pptx")
    shapes = Presentation(tmp_path / "s.pptx").slides[0].shapes
    assert sum(s.has_chart for s in shapes) == 1
    assert next(s for s in shapes if s.has_table).table.cell(1, 1).text == "50.0%"


def test_largest_uses_the_last_month():
    assert largest(shares(ROWS), 1) == ["Y"]


def test_brand_missing_from_last_month_stays_in_excel(tmp_path):
    excel.build(ROWS + [r("2026-01", "A", "Z", 5)], tmp_path / "s.xlsx")
    sheet = load_workbook(tmp_path / "s.xlsx")["All fuels"]
    assert [c.value for c in sheet["A"]] == ["Brand", "Y", "X", "Z"]
