# Car market share in Ukraine: Excel and a slide from one file

Sector: B2C, new passenger cars. Real data: first registrations in Ukraine, January to August 2026.

The script takes a CSV of registrations by month, fuel type and brand and creates two files:

- `share.xlsx` – shares by fuel type. These are `SUMIFS` formulas, so Excel recalculates them when the data changes.
- `one-pager.pptx` – a slide for managers: the conclusion in the title, a chart with the largest competitors and a table by fuel type. The chart can be edited in PowerPoint.

Ready-made examples are in `examples/`.

## Running it

```bash
pip install -r requirements.txt
python -m report --brand BYD --out result
python -m pytest
```

Pass your own file with `--input`. Required columns: `month` (YYYY-MM), `fuel`, `brand`, `registrations`. Duplicates and negative numbers stop the calculation and name the row.

The change in share is measured between the first and last month in the file, in percentage points.

## Design decisions

- **Calculations are separate from layout.** `metrics.py` knows nothing about Excel or PowerPoint, which makes it easy to test.
- **Excel contains formulas, not finished numbers.** An analyst can see where a share comes from and check it.
- **The slide title is built from the data.** It cannot drift from the chart after an update.
- **An error in the file stops the report.** No slide is better than a slide with the wrong share.

## Data

[Vehicles and their owners](https://data.gov.ua/dataset/0ffd8b75-0628-48cc-952a-9302f9799ec0), Ministry of Internal Affairs of Ukraine, Creative Commons Attribution.

Changes: only first registrations of new passenger cars are kept and counted by month, fuel type and brand. VIN codes are not included here. Brand names are as in the register. `python -m report.prepare reestrtz2026.zip` rebuilds `data/`.
