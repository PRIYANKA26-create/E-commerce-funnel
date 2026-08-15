# E-commerce Conversion Funnel Analysis — Runnable Project

## Files
| File | Purpose |
|---|---|
| `01_generate_sample_data.py` | Generates `ecommerce_events.csv` — a realistic sample dataset with a deliberate mobile-checkout bottleneck. Skip this if you use your own dataset instead. |
| `02_funnel_analysis.py` | Full Python (Pandas + Matplotlib) analysis: stage counts, conversion/drop-off rates, device segmentation, and two charts. |
| `funnel_analysis.sql` | Pure SQL version of the same analysis (SQLite/Postgres/MySQL-compatible). |
| `03_run_sql_in_sqlite.py` | Loads the CSV into a local SQLite DB (`funnel.db`) and runs `funnel_analysis.sql`, so you can execute the SQL without installing a database server. |

## How to run

```bash
pip install pandas numpy matplotlib

python3 01_generate_sample_data.py     # creates ecommerce_events.csv
python3 02_funnel_analysis.py          # Python analysis + charts
python3 03_run_sql_in_sqlite.py        # SQL analysis via SQLite
```

## Using your own dataset instead
If you download a real dataset (e.g. from Kaggle), just produce a CSV called
`ecommerce_events.csv` with these 4 columns, then run scripts 02 and 03 as-is:

| column | meaning |
|---|---|
| `user_id` | unique visitor/customer ID |
| `event_time` | timestamp of the event |
| `stage` | one of: `visit`, `product_view`, `add_to_cart`, `purchase` |
| `device` | e.g. `mobile`, `desktop`, `tablet` |

If your raw dataset uses different stage/page names (e.g. Kaggle's
`home_page` / `search_page` / `payment_page` / `confirmation_page`), just
rename them to the 4 stage names above with a `.replace()` in pandas or a
`CASE WHEN` in SQL before running the rest of the pipeline.

## What the results show (on the sample data)
- Overall conversion (visit → purchase): **10.3%**
- Biggest bottleneck: **add_to_cart → purchase on mobile** (27.8% conversion
  vs. 53.8% on desktop) — i.e. mobile checkout is losing roughly twice the
  users desktop does at the same step.
- This is the kind of finding you'd write up as: *"Mobile users add items to
  cart at a similar rate to desktop, but drop off at checkout almost 2x more
  — investigate mobile checkout UX, page load speed, and payment options."*

## Output files (after running)
- `funnel_summary.csv` — overall funnel table
- `funnel_by_device.csv` — funnel by device
- `funnel_chart.png` — funnel bar chart
- `dropoff_by_device.png` — drop-off comparison chart
- `funnel.db` — SQLite database with the loaded data, queryable with any SQL client
