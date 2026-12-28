import argparse
from pathlib import Path

from . import excel, slide
from .metrics import headline, read_sales
from .prepare import DATA

parser = argparse.ArgumentParser(description="Market share report: Excel and a slide")
parser.add_argument("--input", type=Path, default=DATA)
parser.add_argument("--brand", default="TOYOTA")
parser.add_argument("--out", type=Path, default=Path("examples"))
args = parser.parse_args()

try:
    rows = read_sales(args.input)
except (OSError, ValueError) as error:
    parser.error(str(error))
if args.brand not in {r["brand"] for r in rows}:
    parser.error(f"Brand '{args.brand}' is not in the file")
args.out.mkdir(parents=True, exist_ok=True)
excel.build(rows, args.out / "share.xlsx")
slide.build(rows, args.brand, args.out / "one-pager.pptx")
print(headline(rows, args.brand))
