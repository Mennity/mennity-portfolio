# Python Orders → Report Automation Tool

A single-file, **pure standard-library** CLI that turns a messy client orders CSV
(duplicates, bad emails, mixed date formats, inconsistent region spelling) into a
cleaned dataset plus a human-readable summary report — the kind of tool a client
asks for when their export is "too dirty for Excel pivot tables".

## Files

| File | Purpose |
|---|---|
| `orders_report.py` | the tool (Python 3.8+, no pip installs, no network) |
| `sample_orders.csv` | deliberately messy 16-row input (3 exact dupes, 1 repeated order id, 5 bad rows, 3 date formats) |

## Run it

```bash
python orders_report.py sample_orders.csv
# or
python orders_report.py data.csv --outdir out --top 5
```

Console output (progress log):

```
[1/5] Load       reading sample_orders.csv
         raw rows: 16
[2/5] Dedupe     exact duplicates + repeated order ids (keep first)
         exact duplicates removed: 3, repeated order ids kept-first: 1
[3/5] Validate   emails, amounts, required fields, dates
         rejected: 5 (1x invalid email, 1x undatable order_date, 1x missing customer, 1x non-positive amount, 1x non-numeric amount)
[4/5] Normalize  dates to ISO-8601, unify region spelling
         date formats seen: 3x ISO, 3x US (assumed month-first), 1x EU (day-first), regions unified: 2
[5/5] Aggregate  writing cleaned_orders.csv, rejected_rows.csv, report.txt
Done — 5/5 steps OK. Report written to .../report.txt
```

## Outputs

- `cleaned_orders.csv` — 7 good rows, dates normalized to ISO-8601, regions unified (`CN → China`), emails lowercased
- `rejected_rows.csv` — the 5 bad rows with an `issues` column (why each was rejected)
- `report.txt` — totals, average order, date range, revenue by region / top products / top customers with ASCII bars, and a data-quality section

## Design notes

- **Keep-first dedupe** with separate accounting for exact duplicates vs. repeated `order_id` — both are common in real client exports.
- **Date ambiguity is documented, not hidden**: mixed `MM/DD/YYYY` vs `DD.MM.YYYY` with both parts ≤ 12 is assumed month-first (US) and the log says so explicitly.
- **Reject with reasons, never guess**: every rejected row is written out so the client can see *exactly* what was wrong instead of silently dropping money.
- Swappable to `pandas` in one file for 100k+ rows; the 5-step pipeline structure stays the same.

Practice project by Ma (@mennity).
