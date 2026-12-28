# Cosmetics market share: Excel and a slide from one file

Sector: B2C, face care. All data is synthetic and the brands are fictional.

The script takes a CSV of sales by month, channel and brand and creates two files:

- `share.xlsx` – shares by channel. These are `SUMIFS` formulas, so Excel recalculates them when the data changes.
- `one-pager.pptx` – a slide for managers: the conclusion in the title, a chart and a table by channel. The chart can be edited in PowerPoint.

Ready-made examples are in `examples/`.

## Running it

```bash
pip install -r requirements.txt
python -m report --brand "Mavka" --out result
python -m pytest
```

Pass your own file with `--input`. Required columns: `month` (YYYY-MM), `channel`, `brand`, `value`. Duplicates and negative sales stop the calculation and name the row.

The change in share is measured between the first and last month in the file, in percentage points.

## Design decisions

- **Calculations are separate from layout.** `metrics.py` knows nothing about Excel or PowerPoint, which makes it easy to test.
- **Excel contains formulas, not finished numbers.** An analyst can see where a share comes from and check it.
- **The slide title is built from the data.** It cannot drift from the chart after an update.
- **An error in the file stops the report.** No slide is better than a slide with the wrong share.
