"""Creates data/sales.csv. The seed is fixed, so output is stable."""
import csv
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
BRANDS = {"Лелітка": (30, 0.9), "Мавка": (24, -0.5), "Роса": (18, 0.2), "Verba": (16, -0.4), "Інші": (12, -0.2)}
CHANNELS = {"Дрогері": 5.0, "Аптеки": 2.2, "Онлайн": 3.1}


def main():
    rnd = random.Random(5)
    rows = []
    for m in range(1, 7):
        for channel, size in CHANNELS.items():
            for brand, (base, trend) in BRANDS.items():
                value = (base + trend * m) * size * 1000 * rnd.uniform(0.95, 1.05)
                rows.append([f"2026-{m:02}", channel, brand, round(value)])
    DATA.parent.mkdir(exist_ok=True)
    with open(DATA, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([["month", "channel", "brand", "value"], *rows])


if __name__ == "__main__":
    main()
