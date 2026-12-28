import pytest
from openpyxl import load_workbook
from pptx import Presentation

from report import excel, slide
from report.metrics import change_pp, headline, read_sales, shares


def r(month, channel, brand, value):
    return dict(month=month, channel=channel, brand=brand, value=value)


ROWS = [r("2026-01", "A", "X", 20), r("2026-01", "A", "Y", 80),
        r("2026-02", "A", "X", 30), r("2026-02", "A", "Y", 30), r("2026-02", "B", "Y", 40)]


def test_shares_and_change():
    assert shares(ROWS)["2026-02"] == {"X": 0.3, "Y": 0.7}
    assert shares(ROWS, "A")["2026-02"] == {"X": 0.5, "Y": 0.5}
    assert change_pp(shares(ROWS), "X") == pytest.approx(10)


def test_headline_direction():
    assert headline(ROWS, "X") == "X: частка 30,0%, зростання на 10,0 в.п. за період"
    assert "падіння на 10,0 в.п." in headline(ROWS, "Y")
    assert "без змін" in headline(ROWS[:2], "X")


@pytest.mark.parametrize("body", ["2026-01,A,X,1\n2026-01,A,X,2\n", "2026-01,A,X,-1\n", "2026-1,A,X,1\n",
                                  "2026-01,A,X,abc\n", "2026-01,A,X,nan\n", ""])
def test_bad_input_is_refused(tmp_path, body):
    path = tmp_path / "s.csv"
    path.write_text("month,channel,brand,value\n" + body, encoding="utf-8")
    with pytest.raises(ValueError):
        read_sales(path)


def test_missing_column_is_named(tmp_path):
    path = tmp_path / "s.csv"
    path.write_text("month,brand,value\n2026-01,X,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="channel"):
        read_sales(path)


def test_files_open(tmp_path):
    excel.build(ROWS, tmp_path / "s.xlsx")
    wb = load_workbook(tmp_path / "s.xlsx")
    assert wb.sheetnames == ["Дані", "Усі канали", "A", "B"]
    assert wb["A"]["B2"].value.startswith("=IFERROR(SUMIFS(")
    slide.build(ROWS, "X", tmp_path / "s.pptx")
    shapes = Presentation(tmp_path / "s.pptx").slides[0].shapes
    assert sum(s.has_chart for s in shapes) == 1
    assert next(s for s in shapes if s.has_table).table.cell(1, 1).text == "50,0%"
