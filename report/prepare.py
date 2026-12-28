"""Builds data/registrations.csv: python -m report.prepare reestrtz2026.zip

Source: Ministry of Internal Affairs of Ukraine, vehicle register, CC BY
https://data.gov.ua/dataset/0ffd8b75-0628-48cc-952a-9302f9799ec0
Keeps first registrations of new passenger cars and counts them by month, fuel
and brand. VIN codes and other vehicle details are not carried over.
"""
import csv
import io
import sys
import zipfile
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "registrations.csv"
# Codes of a first registration of a new vehicle, imported or built in Ukraine.
NEW_VEHICLE = {"99", "105", "180", "184", "185"}
FUEL = {
    "БЕНЗИН": "Petrol", "ДИЗЕЛЬНЕ ПАЛИВО": "Diesel", "ЕЛЕКТРО": "Electric",
    "ЕЛЕКТРО АБО БЕНЗИН": "Hybrid", "ЕЛЕКТРО АБО ДИЗЕЛЬНЕ ПАЛИВО": "Hybrid",
    "БЕНЗИН, ГАЗ АБО ЕЛЕКТРО": "Hybrid",
}


def main(source):
    counts = Counter()
    with zipfile.ZipFile(source) as z, z.open(z.namelist()[0]) as raw:
        for r in csv.DictReader(io.TextIOWrapper(raw, "utf-8-sig"), delimiter=";"):
            code = r["CD.OPER_CODE||'-'||CD.OPERAS"].split(" ", 1)[0]
            if r["KIND"] == "ЛЕГКОВИЙ" and code in NEW_VEHICLE:
                _, month, year = r["D_REG"].split(".")
                counts[f"20{year}-{month}", FUEL.get(r["FUEL"], "Gas and other"), r["BRAND"].strip()] += 1
    DATA.parent.mkdir(exist_ok=True)
    with open(DATA, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [["month", "fuel", "brand", "registrations"], *([*k, n] for k, n in sorted(counts.items()))])


if __name__ == "__main__":
    main(sys.argv[1])
