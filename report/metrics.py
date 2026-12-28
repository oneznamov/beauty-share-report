"""Market share calculations. Shares are fractions, changes are percentage points."""
import csv
from collections import defaultdict


def read_sales(path):
    rows, seen = [], set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            key = (r["month"], r["channel"], r["brand"])
            if key in seen:
                raise ValueError(f"Row {n}: duplicate {key}")
            seen.add(key)
            value = float(r["value"])
            if value < 0:
                raise ValueError(f"Row {n}: negative value")
            rows.append({**r, "value": value})
    if not rows:
        raise ValueError("No sales rows")
    return rows


def shares(rows, channel=None):
    """{month: {brand: share}}"""
    sums = defaultdict(lambda: defaultdict(float))
    for r in rows:
        if channel in (None, r["channel"]):
            sums[r["month"]][r["brand"]] += r["value"]
    result = {}
    for month in sorted(sums):
        total = sum(sums[month].values())
        result[month] = {b: v / total if total else 0.0 for b, v in sums[month].items()}
    return result


def change_pp(by_month, brand):
    """Change between the first and the last month."""
    months = list(by_month)
    return 100 * (by_month[months[-1]].get(brand, 0) - by_month[months[0]].get(brand, 0))


def headline(rows, brand):
    by_month = shares(rows)
    share = 100 * by_month[list(by_month)[-1]].get(brand, 0)
    delta = round(change_pp(by_month, brand), 1)
    if delta == 0:
        move = "без змін"
    else:
        move = f"{'зростання' if delta > 0 else 'падіння'} на {abs(delta):.1f} в.п."
    return f"{brand}: частка {share:.1f}%, {move} за період".replace(".", ",").replace("в,п,", "в.п.")
